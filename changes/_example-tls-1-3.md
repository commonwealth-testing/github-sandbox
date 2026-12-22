# Require TLS 1.3 on the sandbox web server (EXAMPLE)

> This is a fictional, finished example. Copy `_template.md`, not this file.

- **Change request:** #0 (example)
- **System:** Cloudflare
- **Type:** normal
- **Requested by:** A. Example
- **Requested on:** 2026-12-01
- **Planned for:** 2026-12-03 18:00 (low traffic)
- **Related:** none

## What and why

Raise the minimum TLS version for `www.example.test` from 1.2 to 1.3. Our Acceptable Use and security baseline now require modern encryption, and no supported client needs 1.2.

## Exact change

| Item | Before | After |
|---|---|---|
| Minimum TLS version | 1.2 | 1.3 |

## Risk and impact

Very old clients (older than about 2018) would fail to connect. Support logs show none in the last 90 days. Failures would show within minutes in the error rate.

## Verification

1. `openssl s_client -tls1_2 -connect www.example.test:443` fails. Expected: handshake failure.
2. `openssl s_client -tls1_3 -connect www.example.test:443` succeeds. Expected: connected.
3. Error rate on the dashboard stays flat for 30 minutes.

## Rollback

Set the minimum TLS version back to 1.2 in the dashboard. Takes about 2 minutes and is fully reversible.

## Approval and execution

- **Approved by:** B. Sample, 2026-12-02
- **Executed by:** A. Example
- **Executed on:** 2026-12-03 18:10 (America/New_York)
- **Result:** as planned
- **Evidence:** link to the dashboard audit log entry

## Post-deployment

- **Verification results:** checks 1 to 3 all passed as expected.
- **Issues found:** none
- **Follow-ups:** none
- **Signed off by:** B. Sample, 2026-12-03
