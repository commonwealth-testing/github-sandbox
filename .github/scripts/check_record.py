#!/usr/bin/env python3
"""Check a change record against the rules in docs/change-record-rules.md.

Usage: check_record.py LABELS FILE...
  LABELS  comma-separated PR labels, e.g. "normal,approved"
  FILE    change record files (Markdown)

Prints GitHub Actions annotations (::error file=...::message) and exits 1 if any rule is broken.

Rules checked here:
  - required sections are present
  - R1: planned start and end are UTC ("YYYY-MM-DD HH:MM UTC"), end after start, at most 72 hours apart
        (the 72-hour limit does not apply to emergency changes, whose times are the real times)
  - R3: an emergency change has its justification fields filled in
  - the Type line in the file matches exactly one type label (standard, normal, emergency) on the PR
"""
import re
import sys
from datetime import datetime, timezone

REQUIRED_SECTIONS = [
    "## What and why",
    "## Exact change",
    "## Risk and impact",
    "## Verification",
    "## Rollback",
    "## Emergency justification",
]
TYPES = ("standard", "normal", "emergency")
MAX_WINDOW_HOURS = 72
TIME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}) UTC$")
EMERGENCY_FIELDS = ("What was happening", "Why it could not wait", "Jira issue")


def field(text, name):
    """Value of a '- **Name:** value' line, or None if the line is missing."""
    m = re.search(r"^- \*\*" + re.escape(name) + r":\*\*[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else None


def is_placeholder(value):
    """Empty, missing, or wholly in parentheses (the template's placeholders)."""
    return value is None or value == "" or (value.startswith("(") and value.endswith(")"))


def parse_utc(value):
    m = TIME_RE.match(value or "")
    if not m:
        return None
    try:
        return datetime(*[int(g) for g in m.groups()], tzinfo=timezone.utc)
    except ValueError:
        return None


def check(path, labels):
    errors = []
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lines = set(text.splitlines())

    def err(msg):
        errors.append(f"::error file={path}::{msg}")

    for heading in REQUIRED_SECTIONS:
        if heading not in lines:
            err(f'missing the section "{heading}"')

    # type: the file and the label must agree, and there must be exactly one type label
    type_labels = [t for t in TYPES if t in labels]
    if len(type_labels) != 1:
        err("the pull request needs exactly one type label: standard, normal or emergency")
    file_type = (field(text, "Type") or "").split(" ")[0].lower()
    if file_type not in TYPES:
        err('the "Type" line must be one of: standard, normal, emergency')
    elif type_labels and file_type != type_labels[0]:
        err(f'the file says Type "{file_type}" but the label is "{type_labels[0]}"')
    emergency = "emergency" in labels

    # R1: planned window
    raw_start, raw_end = field(text, "Planned start (UTC)"), field(text, "Planned end (UTC)")
    start, end = parse_utc(raw_start), parse_utc(raw_end)
    if start is None:
        err('"Planned start (UTC)" must look like 2026-12-23 18:00 UTC')
    if end is None:
        err('"Planned end (UTC)" must look like 2026-12-23 20:00 UTC')
    if start and end:
        if end <= start:
            err('"Planned end (UTC)" must be after "Planned start (UTC)"')
        elif not emergency and (end - start).total_seconds() > MAX_WINDOW_HOURS * 3600:
            err(f"the planned window is longer than {MAX_WINDOW_HOURS} hours")

    # R3: emergency justification
    if emergency:
        for name in EMERGENCY_FIELDS:
            value = field(text, name)
            if is_placeholder(value):
                err(f'emergency change: "{name}" is empty or still the template placeholder')
    return errors


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    labels = {l.strip().lower() for l in argv[1].split(",") if l.strip()}
    all_errors = []
    for path in argv[2:]:
        all_errors += check(path, labels)
    for e in all_errors:
        print(e)
    if not all_errors:
        print(f"{len(argv) - 2} record(s) OK")
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
