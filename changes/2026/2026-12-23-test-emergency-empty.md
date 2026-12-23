# TEST emergency-empty: require TLS 1.3 on the sandbox web server

- **Change request:** #0 (example)
- **System:** Cloudflare
- **Type:** emergency
- **Requested by:** A. Example
- **Requested on (UTC):** 2026-12-01
- **Planned start (UTC):** 2026-12-03 23:00 UTC
- **Planned end (UTC):** 2026-12-04 01:00 UTC
- **Related:** none

## What and why

Raise the minimum TLS version for `www.example.test` from 1.2 to 1.3. Our security baseline now requires modern encryption, and no supported client needs 1.2.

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

## Emergency justification

Only for `emergency` changes. For any other type, leave this section as it is.

- **What was happening:** (the problem that required an immediate change)
- **Why it could not wait:** (why waiting for approval was not possible)
- **Jira issue:** (a link, or "none")

