#!/usr/bin/env python3
"""Tests for .github/scripts/check_record.py and audit_notice.py.  Run: python3 tests/test_change_record_rules.py"""
import importlib.util
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / ".github" / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


check_record = load("check_record")
audit_notice = load("audit_notice")
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
import cr_lib  # noqa: E402
import monday_report  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

VALID = """# Block Telnet

- **Change request:** the number of this pull request
- **System:** Firewall
- **Type:** normal
- **Requested by:** someone
- **Requested on (UTC):** 2026-12-23
- **Planned start (UTC):** 2026-12-23 18:00 UTC
- **Planned end (UTC):** 2026-12-23 20:00 UTC
- **Related:** none

## What and why

x

## Exact change

x

## Risk and impact

x

## Verification

x

## Rollback

x

## Emergency justification

Only for `emergency` changes.

- **What was happening:** (the problem)
- **Why it could not wait:** (why)
- **Jira issue:** (a link, or "none")
"""


def errors(text, labels):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(text)
    return check_record.check(f.name, set(labels.split(",")))


def ev(event, label, at, actor="x"):
    return {"event": event, "label": {"name": label}, "created_at": at, "actor": {"login": actor}}


class CheckRecord(unittest.TestCase):
    def test_valid_normal(self):
        self.assertEqual(errors(VALID, "normal"), [])

    def test_template_itself_fails(self):
        tpl = (ROOT / "changes" / "_template.md").read_text()
        self.assertTrue(errors(tpl, "normal"))

    def test_missing_section(self):
        self.assertTrue(any("## Rollback" in e for e in errors(VALID.replace("## Rollback", "## Back out"), "normal")))

    def test_time_not_utc(self):
        bad = VALID.replace("2026-12-23 18:00 UTC", "2026-12-23 6pm ET")
        self.assertTrue(any("Planned start" in e for e in errors(bad, "normal")))

    def test_invalid_date(self):
        bad = VALID.replace("2026-12-23 18:00 UTC", "2026-13-45 18:00 UTC")
        self.assertTrue(any("Planned start" in e for e in errors(bad, "normal")))

    def test_end_before_start(self):
        bad = VALID.replace("2026-12-23 20:00 UTC", "2026-12-23 17:00 UTC")
        self.assertTrue(any("after" in e for e in errors(bad, "normal")))

    def test_window_72_hours_ok_73_fails(self):
        ok = VALID.replace("2026-12-23 20:00 UTC", "2026-12-26 18:00 UTC")
        self.assertEqual(errors(ok, "normal"), [])
        bad = VALID.replace("2026-12-23 20:00 UTC", "2026-12-26 19:00 UTC")
        self.assertTrue(any("72 hours" in e for e in errors(bad, "normal")))

    def test_label_missing_or_duplicate(self):
        self.assertTrue(errors(VALID, "approved"))
        self.assertTrue(errors(VALID, "normal,standard"))

    def test_type_label_mismatch(self):
        self.assertTrue(any("label" in e for e in errors(VALID, "standard")))

    def test_type_line_unfilled(self):
        bad = VALID.replace("- **Type:** normal", "- **Type:** standard / normal / emergency")
        self.assertTrue(any("Type" in e for e in errors(bad, "normal")))

    def test_emergency_needs_justification(self):
        text = VALID.replace("- **Type:** normal", "- **Type:** emergency")
        e = errors(text, "emergency")
        self.assertEqual(len([x for x in e if "emergency change" in x]), 3)

    def test_emergency_filled_and_exempt_from_72h(self):
        text = (VALID.replace("- **Type:** normal", "- **Type:** emergency")
                .replace("(the problem)", "Port 23 under attack")
                .replace("(why)", "Attack in progress")
                .replace('(a link, or "none")', "none")
                .replace("2026-12-23 20:00 UTC", "2027-01-30 20:00 UTC"))
        self.assertEqual(errors(text, "emergency"), [])

    def test_justification_not_needed_for_normal(self):
        self.assertEqual(errors(VALID, "normal"), [])


class AuditNotice(unittest.TestCase):
    def test_approved_then_deployed_ok(self):
        events = [ev("labeled", "approved", "2026-12-23T10:00:00Z"), ev("labeled", "deployed", "2026-12-23T11:00:00Z")]
        self.assertIsNone(audit_notice.decide(events, {"deployed", "normal"}))

    def test_deployed_never_approved(self):
        events = [ev("labeled", "deployed", "2026-12-23T11:00:00Z")]
        self.assertIn("without ever being approved", audit_notice.decide(events, {"deployed"}))

    def test_approved_after_deployed(self):
        events = [ev("labeled", "deployed", "2026-12-23T11:00:00Z"), ev("labeled", "approved", "2026-12-23T12:00:00Z")]
        self.assertIn("approved only at", audit_notice.decide(events, {"deployed", "approved"}))

    def test_deployed_with_issues_counts(self):
        events = [ev("labeled", "deployed-with-issues", "2026-12-23T11:00:00Z")]
        self.assertIsNotNone(audit_notice.decide(events, {"deployed-with-issues"}))

    def test_only_approved_is_fine(self):
        events = [ev("labeled", "approved", "2026-12-23T10:00:00Z")]
        self.assertIsNone(audit_notice.decide(events, {"approved"}))

    def test_emergency_exempt(self):
        events = [ev("labeled", "deployed", "2026-12-23T11:00:00Z")]
        self.assertIsNone(audit_notice.decide(events, {"deployed", "emergency"}))

    def test_not_repeated(self):
        events = [ev("labeled", "deployed", "2026-12-23T11:00:00Z")]
        self.assertIsNone(audit_notice.decide(events, {"deployed", "audit-notice"}))

    def test_relabel_uses_first_time(self):
        events = [ev("labeled", "approved", "2026-12-23T10:00:00Z"), ev("unlabeled", "approved", "2026-12-23T10:30:00Z"),
                  ev("labeled", "deployed", "2026-12-23T11:00:00Z"), ev("labeled", "approved", "2026-12-23T13:00:00Z")]
        self.assertIsNone(audit_notice.decide(events, {"deployed", "approved"}))


GOOD_REPORT = """/executed
Executed on (UTC): 2026-12-23 19:10
Result: as planned
Evidence: link
Verification results: checks passed
Issues found: none
Deviation from plan: none
Follow-ups: none
"""
WINDOW = (datetime(2026, 12, 23, 18, 0, tzinfo=timezone.utc), datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc))
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)


class CompletionReport(unittest.TestCase):
    def test_not_a_report(self):
        self.assertIsNone(cr_lib.parse_report("looks good\n/executed"))
        self.assertIsNone(cr_lib.parse_report("/executedx\nResult: a"))

    def test_good_report_accepted(self):
        r = cr_lib.parse_report(GOOD_REPORT)
        self.assertEqual(cr_lib.validate_report(r, WINDOW, NOW), [])
        self.assertEqual(cr_lib.report_status(r), "deployed")

    def test_crlf_and_utc_suffix(self):
        r = cr_lib.parse_report(GOOD_REPORT.replace("19:10", "19:10 UTC").replace("\n", "\r\n"))
        self.assertEqual(cr_lib.validate_report(r, WINDOW, NOW), [])

    def test_missing_field(self):
        r = cr_lib.parse_report(GOOD_REPORT.replace("Evidence: link\n", ""))
        self.assertTrue(any("Evidence" in e for e in cr_lib.validate_report(r, WINDOW, NOW)))

    def test_bad_time_and_future(self):
        r = cr_lib.parse_report(GOOD_REPORT.replace("2026-12-23 19:10", "yesterday"))
        self.assertTrue(any("must look like" in e for e in cr_lib.validate_report(r, WINDOW, NOW)))
        r = cr_lib.parse_report(GOOD_REPORT.replace("2026-12-23 19:10", "2027-01-05 10:00"))
        self.assertTrue(any("future" in e for e in cr_lib.validate_report(r, None, NOW)))

    def test_outside_window_needs_deviation(self):
        late = GOOD_REPORT.replace("2026-12-23 19:10", "2026-12-23 21:30")
        self.assertTrue(any("Deviation" in e for e in cr_lib.validate_report(cr_lib.parse_report(late), WINDOW, NOW)))
        explained = late.replace("Deviation from plan: none", "Deviation from plan: waited for the vendor")
        self.assertEqual(cr_lib.validate_report(cr_lib.parse_report(explained), WINDOW, NOW), [])

    def test_inside_window_none_ok_and_no_window_skips(self):
        late = GOOD_REPORT.replace("2026-12-23 19:10", "2026-12-23 21:30")
        self.assertEqual(cr_lib.validate_report(cr_lib.parse_report(late), None, NOW), [])

    def test_issues_found_sets_status(self):
        r = cr_lib.parse_report(GOOD_REPORT.replace("Issues found: none", "Issues found: one client broke"))
        self.assertEqual(cr_lib.report_status(r), "deployed-with-issues")

    def test_window_from_record(self):
        self.assertEqual(cr_lib.window_from_record(VALID), (
            datetime(2026, 12, 23, 18, 0, tzinfo=timezone.utc), datetime(2026, 12, 23, 20, 0, tzinfo=timezone.utc)))
        self.assertIsNone(cr_lib.window_from_record("nothing here"))


class ReportTemplate(unittest.TestCase):
    def test_template_round_trips_as_a_blank_report(self):
        report = cr_lib.parse_report(cr_lib.report_template("2026-12-23 15:10"))
        self.assertTrue(cr_lib.is_blank_report({k: "" for k in cr_lib.REPORT_FIELDS}))
        self.assertEqual(report["Executed on (UTC)"], "2026-12-23 15:10")
        self.assertFalse(cr_lib.is_blank_report(report))

    def test_unedited_template_is_rejected(self):
        report = cr_lib.parse_report(cr_lib.report_template("2026-12-23 15:10"))
        errors = cr_lib.validate_report(report, None, datetime(2026, 12, 23, 16, 0, tzinfo=timezone.utc))
        self.assertEqual(len(errors), 6)
        self.assertTrue(all("template text" in e for e in errors))

    def test_bare_command_is_blank(self):
        self.assertTrue(cr_lib.is_blank_report(cr_lib.parse_report("/executed")))
        self.assertFalse(cr_lib.is_blank_report(cr_lib.parse_report("/executed\nResult: done")))

    def test_trail_shows_template_until_a_report_is_accepted(self):
        pr = {"user": {"login": "a"}, "created_at": "2026-12-23T10:00:00Z", "number": 1}
        body = cr_lib.build_trail(pr, None, [], [], [], {})
        self.assertIn("<details>", body)
        self.assertIn("/executed\nExecuted on (UTC): YYYY-MM-DD HH:MM", body)


class Trail(unittest.TestCase):
    PR = {"created_at": "2026-12-23T10:00:00Z", "user": {"login": "alice"}, "merged_at": None}
    EVENTS = [ev("labeled", "normal", "2026-12-23T10:00:05Z", "alice"), ev("labeled", "approved", "2026-12-23T11:00:00Z", "bob"),
              ev("labeled", "something-else", "2026-12-23T11:30:00Z", "bob")]
    REVIEWS = [{"state": "APPROVED", "submitted_at": "2026-12-23T11:01:00Z", "user": {"login": "bob"}},
               {"state": "COMMENTED", "submitted_at": "2026-12-23T11:02:00Z", "user": {"login": "bob"}}]

    def test_timeline_sorted_filtered(self):
        rows = cr_lib.timeline(self.PR, self.EVENTS, self.REVIEWS)
        self.assertEqual([r[1] for r in rows], ["Opened", "Added label `normal`", "Added label `approved`", "Approving review"])

    def test_trail_without_report(self):
        body = cr_lib.build_trail(self.PR, WINDOW, {"approved", "normal"}, self.EVENTS, self.REVIEWS, {})
        self.assertIn(cr_lib.MARKER, body)
        self.assertNotIn(cr_lib.VALID_MARKER, body)
        self.assertIn("**Status:** Approved (the plan)", body)
        self.assertIn("2026-12-23 18:00 to 2026-12-23 20:00 UTC", body)

    def test_trail_with_report_and_state_roundtrip(self):
        report = cr_lib.parse_report(GOOD_REPORT)
        report.update(posted_by="carol", posted_at="2026-12-23T19:20:00Z", url="https://example.test/c")
        body = cr_lib.build_trail(self.PR, WINDOW, {"deployed"}, self.EVENTS, self.REVIEWS, {"report": report})
        self.assertIn(cr_lib.VALID_MARKER, body)
        self.assertEqual(cr_lib.decode_state(body)["report"]["posted_by"], "carol")
        self.assertEqual(cr_lib.decode_state("no state here"), {})

    def test_audit_notice_banner(self):
        body = cr_lib.build_trail(self.PR, None, {"audit-notice", "deployed"}, [], [], {})
        self.assertIn("Audit notice", body)


def mkpr(n, state="open", labels=(), end=None, start=None, created=None, merged=None, reviewed=False):
    return {"number": n, "title": f"CR {n}", "url": f"https://x/{n}", "labels": set(labels), "state": state, "author": "alice",
            "created_at": created or NOW - timedelta(days=20), "merged_at": merged, "start": start, "end": end,
            "audit_reviewed": reviewed}


class MondayReport(unittest.TestCase):
    def test_sections(self):
        prs = [
            mkpr(1, labels={"approved"}, end=NOW - timedelta(days=3)),                       # overdue
            mkpr(2, labels={"deployed"}, end=NOW - timedelta(days=3)),                       # made, not closed (not overdue)
            mkpr(3, labels={"audit-notice", "deployed"}, state="merged", merged=NOW - timedelta(days=2)),
            mkpr(4, labels={"audit-notice"}, reviewed=True),                                 # reviewed: not listed
            mkpr(5, labels={"emergency"}, state="merged", created=NOW - timedelta(days=2), merged=NOW - timedelta(days=1)),
            mkpr(6, labels={"emergency"}, state="merged", created=NOW - timedelta(days=30), merged=NOW - timedelta(days=20)),  # too old
            mkpr(8, state="closed", labels={"audit-notice", "emergency"}, created=NOW - timedelta(days=1)),  # cancelled: ignored
            mkpr(7, start=NOW + timedelta(days=2), end=NOW + timedelta(days=2, hours=2)),    # upcoming, not approved
        ]
        title, body = monday_report.build_report(prs, NOW)
        self.assertEqual(title, "Monday change report 2026-12-24")
        sections = {s.split(" (")[0]: s for s in body.split("## ")[1:]}
        self.assertIn("#1 ", sections["Overdue"]); self.assertNotIn("#2 ", sections["Overdue"])
        self.assertIn("#2 ", sections["Made but not closed"])
        self.assertIn("#3 ", sections["Audit notices not yet reviewed"]); self.assertNotIn("#4 ", sections["Audit notices not yet reviewed"])
        self.assertIn("#5 ", sections["Emergency changes in the last 7 days"]); self.assertNotIn("#6 ", sections["Emergency changes in the last 7 days"])
        self.assertIn("not yet approved", sections["Planned in the next 7 days"])
        self.assertNotIn("#8 ", body)
        self.assertTrue(body.startswith("@commonwealth-testing/security"))

    def test_empty_report(self):
        _, body = monday_report.build_report([], NOW)
        self.assertIn("Nothing is past its planned window.", body)
        self.assertEqual(body.count("(0)"), 5)


if __name__ == "__main__":
    unittest.main(verbosity=1)
