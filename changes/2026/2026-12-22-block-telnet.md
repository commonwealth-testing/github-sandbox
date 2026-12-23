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

- **Approved by:** krobinson-cwg (K. Robinson), 2026-12-23
- **Executed by:** robinsonkw (K. Robinson)
- **Executed on:** 2026-12-23 09:30 (America/New_York), simulated for the sandbox
- **Result:** as planned (simulated: no real firewall exists)
- **Evidence:** none, fictional change

## Post-deployment

Filled in after the change is made, before the pull request is merged.

- **Verification results:** checks 1 and 2 passed as expected (simulated)
- **Issues found:** none
- **Follow-ups:** none
- **Signed off by:** krobinson-cwg (K. Robinson), 2026-12-23
