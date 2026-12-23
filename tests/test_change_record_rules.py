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


if __name__ == "__main__":
    unittest.main(verbosity=1)
