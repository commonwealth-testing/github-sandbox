# Block Telnet (port 23) on the sandbox firewall

- **Change request:** this pull request
- **System:** Firewall (fictional)
- **Type:** normal
- **Requested by:** robinsonkw
- **Requested on (UTC):** 2026-12-23
- **Planned start (UTC):** 2026-12-23 20:36 UTC
- **Planned end (UTC):** 2026-12-24 20:36 UTC
- **Related:** none (sandbox demo)

## What and why

Block inbound Telnet (TCP 23) on the sandbox firewall. Telnet sends everything, including passwords, in clear text, and nothing here needs it. This is a fictional change used to demonstrate the workflow.

## Exact change

| Item | Before | After |
|---|---|---|
| Inbound TCP 23 | Allowed | Blocked |

## Risk and impact

Anything still using Telnet would stop working immediately. Logs show no Telnet traffic in the last 90 days.

## Verification

1. From outside, `nc -vz fw.example.test 23` times out. Expected: connection blocked.
2. HTTPS and SSH to the same host still work. Expected: unaffected.

## Rollback

Re-add the allow rule for TCP 23 in the firewall console. Takes about 2 minutes. Fully reversible.

## Emergency justification

Only for emergency changes.

- **What was happening:** n/a
- **Why it could not wait:** n/a
- **Jira issue:** none
