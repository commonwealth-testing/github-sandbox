# Lower the TTL on the sandbox web record to 5 minutes

- **Change request:** this pull request
- **System:** DNS (fictional)
- **Type:** normal
- **Requested by:** robinsonkw
- **Requested on (UTC):** 2026-12-23
- **Planned start (UTC):** 2026-12-23 20:44 UTC
- **Planned end (UTC):** 2026-12-24 20:44 UTC
- **Related:** none (sandbox demo)

## What and why

Lower the TTL on `www.example.test` from 1 hour to 5 minutes. We are moving the site next week, and a short TTL lets traffic switch quickly and roll back quickly. This is a fictional change used to demonstrate the workflow.

## Exact change

| Item | Before | After |
|---|---|---|
| TTL of `www.example.test` A record | 3600 seconds | 300 seconds |

## Risk and impact

DNS query volume to the authoritative servers goes up roughly 12 times for this name. No user-visible effect. Old cached answers expire within the previous 1 hour TTL.

## Verification

1. `dig +noall +answer www.example.test` shows a TTL of 300 or less. Expected: 300.
2. The site still loads over HTTPS. Expected: unaffected.

## Rollback

Set the TTL back to 3600 in the DNS console. Takes about 1 minute, and the old value is back in cache within an hour.

## Emergency justification

Only for emergency changes.

- **What was happening:** n/a
- **Why it could not wait:** n/a
- **Jira issue:** none
