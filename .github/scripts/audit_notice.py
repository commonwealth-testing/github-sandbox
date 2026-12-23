#!/usr/bin/env python3
"""Decide whether a change request needs an audit notice (rule R2).

Usage: audit_notice.py EVENTS_JSON LABELS
  EVENTS_JSON  file with the issue events of the pull request (GitHub API: repos/OWNER/REPO/issues/N/events)
  LABELS       comma-separated labels on the pull request right now

Prints a one-line reason and exits 0 when a notice is needed (so the workflow can label and comment),
exits 1 when none is needed.

A notice is needed when the change was marked deployed (label "deployed" or "deployed-with-issues")
before it was ever approved (label "approved"), or was approved only after it was marked deployed,
unless the change is an emergency or already carries the label "audit-notice".
"""
import json
import sys

DEPLOYED = {"deployed", "deployed-with-issues"}


def first_time(events, names):
    times = [e["created_at"] for e in events
             if e.get("event") == "labeled" and e.get("label", {}).get("name") in names]
    return min(times) if times else None  # ISO 8601 UTC strings sort correctly


def decide(events, labels):
    if "emergency" in labels or "audit-notice" in labels:
        return None
    approved = first_time(events, {"approved"})
    deployed = first_time(events, DEPLOYED)
    if deployed is None:
        return None
    if approved is None:
        return f"marked deployed at {deployed} without ever being approved"
    if approved > deployed:
        return f"marked deployed at {deployed}, but approved only at {approved}"
    return None


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        events = json.load(fh)
    labels = {l.strip() for l in argv[2].split(",") if l.strip()}
    reason = decide(events, labels)
    if reason:
        print(reason)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
