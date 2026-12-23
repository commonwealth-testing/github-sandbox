#!/usr/bin/env python3
"""The Monday change report (rule R6): opens an issue that lists what needs attention.

Usage: monday_report.py [--dry-run]
Environment: GH_TOKEN, GITHUB_REPOSITORY (or run locally with gh signed in; the repo is then taken from `gh repo view`).

Sections: overdue changes, changes made but not closed, audit notices not yet reviewed,
emergency changes of the last 7 days, and changes planned for the coming 7 days.
"""
import base64
import fnmatch
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cr_lib  # noqa: E402

DEPLOYED = {"deployed", "deployed-with-issues"}
WEEK = timedelta(days=7)


def line(pr, extra=""):
    return f"- #{pr['number']} [{pr['title']}]({pr['url']}){extra}, requested by `{pr['author']}`"


def ago(then, now):
    days = (now - then).days
    return "today" if days == 0 else f"{days} day{'s' if days != 1 else ''} ago"


def build_report(prs, now):
    """Return (title, markdown) for the report. prs: normalized dicts, see collect()."""
    prs = [p for p in prs if p["state"] in ("open", "merged")]  # a pull request closed without merging was cancelled
    open_prs = [p for p in prs if p["state"] == "open"]

    overdue = sorted((p for p in open_prs if not (p["labels"] & DEPLOYED) and p["end"] and p["end"] < now),
                     key=lambda p: p["end"])
    made_open = [p for p in open_prs if p["labels"] & DEPLOYED]
    notices = [p for p in prs if "audit-notice" in p["labels"] and not p["audit_reviewed"]]
    emergencies = [p for p in prs if "emergency" in p["labels"]
                   and (p["created_at"] >= now - WEEK or (p["merged_at"] and p["merged_at"] >= now - WEEK))]
    upcoming = sorted((p for p in open_prs if not (p["labels"] & DEPLOYED) and p["start"] and now <= p["start"] <= now + WEEK),
                      key=lambda p: p["start"])

    out = ["@commonwealth-testing/security: this is the weekly change report. Times are UTC.", ""]

    def section(title, items, render, empty):
        out.append(f"## {title} ({len(items)})")
        out.append("")
        out.extend(render(p) for p in items) if items else out.append(f"_{empty}_")
        out.append("")

    section("Overdue", overdue,
            lambda p: line(p, f": planned end {cr_lib.fmt(p['end'])} UTC ({ago(p['end'], now)}), not marked deployed"),
            "Nothing is past its planned window.")
    section("Made but not closed", made_open,
            lambda p: line(p, f": labeled `{sorted(p['labels'] & DEPLOYED)[0]}`, still open"),
            "Every change that was made has been merged.")
    section("Audit notices not yet reviewed", notices,
            lambda p: line(p, f" ({p['state']})") + "; needs a comment starting with `Audit review:`",
            "No open audit notices.")
    section("Emergency changes in the last 7 days", emergencies,
            lambda p: line(p, f" ({p['state']})") + "; confirm it was a real emergency",
            "No emergency changes.")
    section("Planned in the next 7 days", upcoming,
            lambda p: line(p, f": starts {cr_lib.fmt(p['start'])} UTC, " + ("approved" if "approved" in p["labels"] else "**not yet approved**")),
            "Nothing is planned.")
    return f"Monday change report {now:%Y-%m-%d}", "\n".join(out)


# ---- collecting the data from GitHub -----------------------------------------------------------------------------

def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"gh {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def collect(repo, now):
    raw = json.loads(gh("pr", "list", "--repo", repo, "--state", "all", "--limit", "300", "--json",
                        "number,title,url,labels,state,createdAt,mergedAt,author,headRefOid,files"))
    prs = []
    for p in raw:
        recs = [f["path"] for f in p["files"] if fnmatch.fnmatch(f["path"], "changes/*/*.md")]
        if not recs:
            continue
        labels = {l["name"] for l in p["labels"]}
        window = None
        if p["state"] == "OPEN":
            out = gh("api", f"repos/{repo}/contents/{recs[0]}?ref={p['headRefOid']}", check=False)
            if out:
                window = cr_lib.window_from_record(base64.b64decode(json.loads(out)["content"]).decode("utf-8"))
        reviewed = False
        if "audit-notice" in labels:
            comments = json.loads(gh("api", "--paginate", f"repos/{repo}/issues/{p['number']}/comments"))
            reviewed = any(c["body"].lstrip().lower().startswith("audit review:") for c in comments)
        prs.append({
            "number": p["number"], "title": p["title"], "url": p["url"], "labels": labels,
            "state": p["state"].lower(), "author": p["author"]["login"],
            "created_at": cr_lib.parse_iso(p["createdAt"]),
            "merged_at": cr_lib.parse_iso(p["mergedAt"]) if p["mergedAt"] else None,
            "start": window[0] if window else None, "end": window[1] if window else None,
            "audit_reviewed": reviewed,
        })
    return prs


def main(argv):
    dry = "--dry-run" in argv
    repo = os.environ.get("GITHUB_REPOSITORY") or gh("repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner").strip()
    now = datetime.now(timezone.utc)
    title, body = build_report(collect(repo, now), now)
    if dry:
        print(f"# {title}\n\n{body}")
        return 0
    if gh("issue", "list", "--repo", repo, "--state", "all", "--search", f'"{title}" in:title', "--json", "number", "--jq", "length").strip() != "0":
        print(f'An issue titled "{title}" already exists; nothing to do.')
        return 0
    gh("label", "create", "report", "--repo", repo, "--color", "5319E7", "--description", "A generated report", check=False)
    gh("issue", "create", "--repo", repo, "--title", title, "--body", body, "--label", "report")
    print(f'Created "{title}".')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
