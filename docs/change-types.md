# Change types and statuses

These definitions apply to every change record. The same definitions appear on the change-request dashboard.

## Types

Every change record has exactly one type, written on the `Type` line of the file and set as a label on the pull request. The two must match.

| Type | Meaning | When it is approved | Examples |
|---|---|---|---|
| **standard** | Routine, low risk, well understood, done before. | Before the work | Renewing a certificate; adding a DNS record for an existing service |
| **normal** | Anything that is not standard or emergency. The plan, verification and rollback need review. | Before the work | Changing a firewall rule; changing TLS settings |
| **emergency** | Must be made now to stop or prevent harm, such as an outage or an active security incident. | After the work, but within one business day, with a written justification | Blocking an attacking address; undoing a change that broke production |

If you are unsure between standard and normal, choose **normal**. Security reviews emergencies afterwards, so use that type only when waiting for approval would have caused harm.

*These definitions are a draft, to be confirmed by Security.*

## Statuses (labels on the pull request)

Only one status label is set at a time.

| Status | Label | Meaning |
|---|---|---|
| Draft | none | Being written |
| Waiting for approval | none | Ready for review |
| Approved | `approved` | The plan is approved. The change has not been made yet |
| Deployed | `deployed` | The change was made and the completion report is posted |
| Deployed with issues | `deployed-with-issues` | The change was made, but something went wrong or differed |
| Reverted | `reverted` | The change was made, then rolled back. The reason is in the completion report |
| Closed | merged | Made, verified and recorded |

## Flags (added automatically)

| Label | Meaning |
|---|---|
| `audit-notice` | A rule was broken, for example a change was made before it was approved. Security reviews it and documents the outcome in a comment that starts with `Audit review:` |

## Times

All times are UTC, in the form `2026-12-23 18:00 UTC`, so they line up with the logs. CT is UTC-6 (UTC-5 in summer). ET is UTC-5 (UTC-4 in summer). A planned window can be at most 72 hours. For an emergency change, write the real times.
