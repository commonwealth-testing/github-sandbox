#!/usr/bin/env python3
"""Pure helpers (no network) for the change record trail and the completion report.

See docs/change-record-rules.md. Used by cr_trail.py, tested by tests/test_change_record_rules.py.
"""
import base64
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_record import field, parse_utc  # noqa: E402

MARKER = "<!-- cr-trail -->"
VALID_MARKER = "<!-- report: valid -->"
STATE_RE = re.compile(r"<!-- cr-state:([A-Za-z0-9+/=]*) -->")
ISO = "%Y-%m-%dT%H:%M:%SZ"

REPORT_FIELDS = (
    "Executed on (UTC)",
    "Result",
    "Evidence",
    "Verification results",
    "Issues found",
    "Deviation from plan",
    "Follow-ups",
)
NONE_WORDS = {"none", "no", "n/a", "na", "nil", "-", "nothing"}
TRACKED_LABELS = {"approved", "deployed", "deployed-with-issues", "reverted", "audit-notice",
                  "emergency", "standard", "normal"}
EXEC_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})(?: UTC)?$")
FUTURE_SLACK = timedelta(minutes=5)


def parse_iso(s):
    return datetime.strptime(s, ISO).replace(tzinfo=timezone.utc)


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M")


def is_none(value):
    return value.strip().strip(".").lower() in NONE_WORDS


def parse_executed(value):
    m = EXEC_RE.match((value or "").strip())
    if not m:
        return None
    try:
        return datetime(*[int(g) for g in m.groups()], tzinfo=timezone.utc)
    except ValueError:
        return None


def window_from_record(text):
    """(start, end) from the record's planned fields, or None."""
    start, end = parse_utc(field(text, "Planned start (UTC)")), parse_utc(field(text, "Planned end (UTC)"))
    return (start, end) if start and end else None


# ---- completion report -------------------------------------------------------------------------------------------

def parse_report(body):
    """A completion report is a comment whose first line is exactly /executed. Returns the fields, or None."""
    lines = body.replace("\r\n", "\n").strip().split("\n")
    if not lines or lines[0].strip().lower() != "/executed":
        return None
    report = {}
    for name in REPORT_FIELDS:
        m = re.search(r"^" + re.escape(name) + r"[ \t]*:[ \t]*(.*)$", body, re.M | re.I)
        report[name] = m.group(1).strip() if m else ""
    return report


REPORT_HINTS = {
    "Executed on (UTC)": "YYYY-MM-DD HH:MM",
    "Result": "as planned, or what differed",
    "Evidence": "a link to where it can be seen, never a secret",
    "Verification results": "each check and what was seen",
    "Issues found": "none, or what went wrong",
    "Deviation from plan": "none, or why the time or the steps differed",
    "Follow-ups": "none, or links",
}


def report_template(executed_on=None):
    """The blank completion report, as the text to post. executed_on is a suggestion for the first line."""
    hints = dict(REPORT_HINTS)
    if executed_on:
        hints["Executed on (UTC)"] = executed_on
    return "/executed\n" + "\n".join(f"{name}: {hints[name]}" for name in REPORT_FIELDS)


def is_blank_report(report):
    """True for a bare /executed with no fields filled in."""
    return not any(report.get(name) for name in REPORT_FIELDS)


def validate_report(report, window, now):
    """List of problems with a report (empty means accepted). window is (start, end) or None."""
    errors = []
    for name in REPORT_FIELDS:
        value = report.get(name, "")
        if not value:
            errors.append(f'"{name}" is missing or empty')
        elif value.strip().lower() == REPORT_HINTS[name].lower():
            errors.append(f'"{name}" still has the template text; replace it with the real answer')
    executed = parse_executed(report.get("Executed on (UTC)", ""))
    if report.get("Executed on (UTC)") and executed is None:
        errors.append('"Executed on (UTC)" must look like 2026-12-23 15:10')
    if executed and executed > now + FUTURE_SLACK:
        errors.append('"Executed on (UTC)" is in the future')
    if executed and window:
        start, end = window
        deviation = report.get("Deviation from plan", "")
        if not (start <= executed <= end) and (not deviation or is_none(deviation)):
            errors.append(
                f'"Executed on (UTC)" is outside the planned window ({fmt(start)} to {fmt(end)} UTC), '
                'so "Deviation from plan" must say why (it cannot be "none")')
    return errors


def report_status(report):
    """The status label a report implies."""
    return "deployed" if is_none(report.get("Issues found", "")) else "deployed-with-issues"


# ---- sticky comment ----------------------------------------------------------------------------------------------

def encode_state(state):
    return "<!-- cr-state:" + base64.b64encode(json.dumps(state, sort_keys=True).encode()).decode() + " -->"


def decode_state(body):
    m = STATE_RE.search(body or "")
    if not m or not m.group(1):
        return {}
    try:
        return json.loads(base64.b64decode(m.group(1)).decode())
    except (ValueError, json.JSONDecodeError):
        return {}


def current_status(labels):
    for label, text in (("reverted", "Reverted"), ("deployed-with-issues", "Deployed with issues"),
                        ("deployed", "Deployed"), ("approved", "Approved (the plan)")):
        if label in labels:
            return text
    return "Waiting for approval"


def timeline(pr, events, reviews):
    """Sorted rows (datetime, text, who) built from the PR, its label events and its reviews."""
    rows = [(parse_iso(pr["created_at"]), "Opened", pr["user"]["login"])]
    for e in events:
        name = (e.get("label") or {}).get("name")
        if e.get("event") in ("labeled", "unlabeled") and name in TRACKED_LABELS:
            verb = "Added" if e["event"] == "labeled" else "Removed"
            rows.append((parse_iso(e["created_at"]), f"{verb} label `{name}`", (e.get("actor") or {}).get("login", "?")))
    review_text = {"APPROVED": "Approving review", "CHANGES_REQUESTED": "Requested changes", "DISMISSED": "Review (since dismissed)"}
    for r in reviews:
        if r.get("state") in review_text and r.get("submitted_at"):
            rows.append((parse_iso(r["submitted_at"]), review_text[r["state"]], (r.get("user") or {}).get("login", "?")))
    if pr.get("merged_at"):
        rows.append((parse_iso(pr["merged_at"]), "Merged", (pr.get("merged_by") or {}).get("login", "?")))
    rows.sort(key=lambda r: r[0])
    return rows


def build_trail(pr, window, labels, events, reviews, state):
    """Markdown of the sticky comment."""
    report = state.get("report")
    out = [MARKER, "### Change record trail", "",
           "_Kept automatically from the pull request's history. All times are UTC. Do not edit this comment._", ""]
    out.append(f"**Status:** {current_status(labels)}")
    if "audit-notice" in labels:
        out.append("")
        out.append("> **Audit notice:** a rule was broken on this change. Security reviews it and documents the outcome "
                   "in a comment that starts with `Audit review:`.")
    if window:
        out += ["", f"**Planned window:** {fmt(window[0])} to {fmt(window[1])} UTC"]
    out += ["", "| When (UTC) | Event | Who |", "|---|---|---|"]
    for when, text, who in timeline(pr, events, reviews):
        out.append(f"| {fmt(when)} | {text} | `{who}` |")
    out += ["", "#### Completion report"]
    if report:
        out += ["", f"Posted by `{report['posted_by']}` at {report['posted_at'].replace('T', ' ').replace('Z', '')} UTC ([comment]({report['url']})).",
                "", "| Field | Value |", "|---|---|"]
        for name in REPORT_FIELDS:
            out.append(f"| {name} | {report.get(name, '').replace('|', '/')} |")
    else:
        out += ["", "_None yet. After making the change, post a comment that starts with `/executed` and has these lines._", "",
                "<details><summary>Report template (copy, fill in, post as a comment)</summary>", "",
                "```", report_template(), "```", "", "</details>"]
    out += ["", encode_state(state)]
    if report:
        out.append(VALID_MARKER)
    return "\n".join(out) + "\n"
