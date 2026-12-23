#!/usr/bin/env python3
"""Keep the change record trail (a sticky comment) up to date and accept completion reports (/executed).

Runs from .github/workflows/cr-trail.yml on pull request, review and comment events.
Environment: GH_TOKEN, GITHUB_REPOSITORY, GITHUB_EVENT_NAME, GITHUB_EVENT_PATH.
Rules: docs/change-record-rules.md (R2, R4, R5, R7).
"""
import base64
import fnmatch
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_notice  # noqa: E402
import cr_lib  # noqa: E402

REPO = os.environ["GITHUB_REPOSITORY"]
BOT = "github-actions[bot]"
ALLOWED = {"OWNER", "MEMBER", "COLLABORATOR"}


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"gh {' '.join(args)} failed: {r.stderr.strip()}")
    return r


def parse_stream(out):
    """gh --paginate prints one JSON array per page; join them."""
    dec, i, items, out = json.JSONDecoder(), 0, [], out.strip()
    while i < len(out):
        obj, i = dec.raw_decode(out, i)
        items.append(obj)
        while i < len(out) and out[i].isspace():
            i += 1
    if not items:
        return []
    if all(isinstance(x, list) for x in items):
        return [y for x in items for y in x]
    return items[0] if len(items) == 1 else items


def api(path, *extra, method="GET", paginate=False, check=True):
    args = ["api"] + (["--paginate"] if paginate else []) + (["-X", method] if method != "GET" else []) + [path, *extra]
    return parse_stream(gh(*args, check=check).stdout)


def comment(n, body):
    api(f"repos/{REPO}/issues/{n}/comments", "-f", f"body={body}", method="POST")


def labels_of(n):
    return {l["name"] for l in api(f"repos/{REPO}/issues/{n}/labels", paginate=True)}


def main():
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    name = os.environ["GITHUB_EVENT_NAME"]
    n = (event.get("pull_request") or event["issue"])["number"]
    pr = api(f"repos/{REPO}/pulls/{n}")
    if name == "issue_comment" and pr["state"] != "open":
        return

    files = [f["filename"] for f in api(f"repos/{REPO}/pulls/{n}/files", paginate=True)
             if f["status"] != "removed" and fnmatch.fnmatch(f["filename"], "changes/*/*.md")]
    if not files:
        print("No change record in this pull request.")
        return

    window = None
    rec = api(f"repos/{REPO}/contents/{files[0]}?ref={pr['head']['sha']}", check=False)
    if isinstance(rec, dict) and "content" in rec:
        window = cr_lib.window_from_record(base64.b64decode(rec["content"]).decode("utf-8"))

    comments = api(f"repos/{REPO}/issues/{n}/comments", paginate=True)
    sticky = next((c for c in comments if cr_lib.MARKER in c["body"] and c["user"]["login"] == BOT), None)
    state = cr_lib.decode_state(sticky["body"]) if sticky else {}

    accepted = False
    if name == "issue_comment":
        c = event["comment"]
        report = cr_lib.parse_report(c["body"])
        if report is None:
            if c["body"].lstrip().lower().startswith("/executed") and c["user"]["type"] != "Bot":
                comment(n, "The first line of a completion report must be exactly `/executed`, with the fields on the lines below it. "
                           "See `changes/_template.md`.")
        elif c["author_association"] not in ALLOWED:
            print(f"Ignoring a report from {c['user']['login']} ({c['author_association']}).")
        elif cr_lib.is_blank_report(report):
            now = datetime.now(timezone.utc)
            comment(n, "Here is the completion report to copy. Fill in each line and post it as a new comment "
                       "(the time on the first line is the current UTC time; change it to when the change was actually made).\n\n"
                       "```\n" + cr_lib.report_template(now.strftime("%Y-%m-%d %H:%M")) + "\n```\n\n"
                       "Edits to a posted report are ignored, so post a new comment if something changes.")
        else:
            errors = cr_lib.validate_report(report, window, datetime.now(timezone.utc))
            if errors:
                comment(n, f"Completion report from `{c['user']['login']}` **not accepted**:\n\n" +
                        "\n".join(f"- {e}" for e in errors) + "\n\nPost a corrected `/executed` comment. Edits to this comment are ignored.")
            else:
                report.update(posted_by=c["user"]["login"], posted_at=c["created_at"], url=c["html_url"])
                state["report"] = report
                accepted = True
                status = cr_lib.report_status(report)
                api(f"repos/{REPO}/issues/{n}/labels", "-f", f"labels[]={status}", method="POST")
                for other in {"approved", "deployed", "deployed-with-issues"} - {status}:
                    api(f"repos/{REPO}/issues/{n}/labels/{other}", method="DELETE", check=False)

    events = api(f"repos/{REPO}/issues/{n}/events", paginate=True)
    reviews = api(f"repos/{REPO}/pulls/{n}/reviews", paginate=True)
    labels = labels_of(n)

    if accepted:  # R2: the bot's own label does not start the audit-notice workflow, so check here
        reason = audit_notice.decide(events, labels)
        if reason:
            gh("label", "create", "audit-notice", "--repo", REPO, "--color", "B60205",
               "--description", "A rule was broken; Security reviews and documents it", check=False)
            api(f"repos/{REPO}/issues/{n}/labels", "-f", "labels[]=audit-notice", method="POST")
            comment(n, f"**Audit notice.** This change was {reason}. Non-emergency changes are approved before they are made "
                       "(rule R2 in `docs/change-record-rules.md`).\n\n"
                       "@commonwealth-testing/security: please review and document the outcome in a comment that starts with `Audit review:`.")
            labels = labels_of(n)
            events = api(f"repos/{REPO}/issues/{n}/events", paginate=True)

    body = cr_lib.build_trail(pr, window, labels, events, reviews, state)
    if sticky is None:
        api(f"repos/{REPO}/issues/{n}/comments", "-f", f"body={body}", method="POST")
    elif sticky["body"].strip() != body.strip():
        api(f"repos/{REPO}/issues/comments/{sticky['id']}", "-f", f"body={body}", method="PATCH")

    if accepted:  # labels set by the bot do not start the merge gate, so re-run its latest run
        runs = api(f"repos/{REPO}/actions/workflows/merge-gate.yml/runs?head_sha={pr['head']['sha']}&event=pull_request&per_page=1")
        ids = [r["id"] for r in runs.get("workflow_runs", [])] if isinstance(runs, dict) else []
        if ids:
            r = gh("api", "-X", "POST", f"repos/{REPO}/actions/runs/{ids[0]}/rerun", check=False)
            print("Re-ran the merge gate." if r.returncode == 0 else f"Could not re-run the merge gate: {r.stderr.strip()}")

    if name == "pull_request_review" or (name == "pull_request" and event.get("action") in ("labeled", "unlabeled")):
        # the approval is a label plus a review, in either order; the run from whichever came first fails and would stay red next to the passing one
        runs = api(f"repos/{REPO}/actions/workflows/approval-gate.yml/runs?head_sha={pr['head']['sha']}&per_page=30")
        stale = [r["id"] for r in runs.get("workflow_runs", []) if r.get("conclusion") == "failure" and r.get("event") in ("pull_request", "pull_request_review")] if isinstance(runs, dict) else []
        for run_id in stale:
            r = gh("api", "-X", "POST", f"repos/{REPO}/actions/runs/{run_id}/rerun", check=False)
            print(f"Re-ran approval gate run {run_id}." if r.returncode == 0 else f"Could not re-run approval gate run {run_id}: {r.stderr.strip()}")


if __name__ == "__main__":
    main()
