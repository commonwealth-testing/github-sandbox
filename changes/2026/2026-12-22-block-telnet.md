# Block Telnet (port 23) on the sandbox firewall

- **Change request:** the number of this pull request
- **System:** Firewall (fictional)
- **Type:** normal
- **Requested by:** robinsonkw (K. Robinson)
- **Requested on:** 2026-12-22
- **Planned for:** as soon as approved
- **Related:** none (sandbox test)

## What and why

Block inbound Telnet (TCP 23) on the sandbox firewall. Telnet sends everything, including passwords, in clear text, and nothing here needs it. This is a fictional change used to test the sandbox workflow.

## Exact change

The values before and after, so this file is the diff. A table is fine.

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

## Approval and execution

- **Approved by:** (name, date; a person other than the requester once there is one)
- **Executed by:** (name)
- **Executed on:** (date and time, with the time zone)
- **Result:** (what happened; "as planned" or what differed)
- **Evidence:** (a link to where it can be seen, never a secret)

## Post-deployment

Filled in after the change is made, before the pull request is merged.

- **Verification results:** (each check from *Verification* and what was seen)
- **Issues found:** (none, or what went wrong or differed, and what was done about it)
- **Follow-ups:** (none, or the new change records or tickets, with links)
- **Signed off by:** (name, date)
