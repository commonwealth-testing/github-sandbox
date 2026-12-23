# Change record rules (specification)

Status: **draft for review.** Nothing in this document is enforced yet. It records the decisions made so far, how each will be enforced, and the open questions. Build order is at the end.

## 1. Definitions

| Term | Meaning | Approval | Typical examples |
|---|---|---|---|
| **standard** | Routine, low risk, well understood, done before | Approved before the work | Renewing a certificate, adding a DNS record for an existing service |
| **normal** | Anything not standard or emergency. Needs review of the plan, verification and rollback | Approved before the work | Changing a firewall rule, changing TLS settings |
| **emergency** | Must be made now to stop or prevent harm (outage, active security incident) | Made first, recorded within one business day, **requires a written justification** | Blocking an attacking address, reverting a broken change |

*Draft definitions: to be confirmed by Security.*

### Status labels (only one at a time)

| Label | Meaning |
|---|---|
| (none, draft) | Being written |
| (none, ready) | Waiting for approval |
| `approved` | Approved, not yet made |
| `deployed` | Made, written up, waiting to merge |
| `deployed-with-issues` | Made, but something went wrong or differed |
| `reverted` | Made, then rolled back. The reason is in Post-deployment |
| merged | Closed: made, verified and recorded |

### Flag labels (added automatically)

| Label | Meaning |
|---|---|
| `audit-notice` | A rule was broken (for example made before approval). Security must review and document it |

## 2. Times

- **All times in a record are UTC**, so they line up with logs. Format: `YYYY-MM-DD HH:MM UTC`.
- **Planned window:** a start and an end, both UTC. "As soon as approved" is no longer accepted, except for `emergency`, where the field holds the real time.
- The CT office is UTC-6 (UTC-5 in daylight time) and ET is UTC-5 (UTC-4). The template will include that reminder.

### Fields

| Field | Who writes it | Notes |
|---|---|---|
| Planned start (UTC), Planned end (UTC) | Requester | Checked for format. End after start |
| Emergency justification | Requester | Required when the label is `emergency`. Checked before approval counts |
| Approved by / Approved on (UTC) | **Action**, from the `approved` label event | Nobody types it |
| Marked deployed by / on (UTC) | **Action**, from the `deployed` label event | Nobody types it |
| Executed by, Executed on (UTC), Result, Evidence | Person who made the change | The Action cannot know when the work really happened |
| Deviation from plan | Person who made the change | Required when Executed on is outside the planned window (see 4) |

## 3. Rules and what happens when they are broken

| # | Rule | Enforced by | When broken |
|---|---|---|---|
| R1 | Planned start and end are present, in UTC format, end after start | `required sections` check | **Check fails** |
| R2 | A non-emergency change is approved before it is marked `deployed` | Action on label events | **Audit notice** (phase 1). Becomes a blocking failure later (phase 3) |
| R3 | An `emergency` change has a justification | Approval gate | **Check fails** |
| R4 | Approved by/on and Marked deployed by/on are written by the Action | Action | n/a |
| R5 | If Executed on is outside the planned window, Deviation from plan is filled in | Merge gate | **Check fails** until documented |
| R6 | Every change planned last week and not yet deployed and closed is reported | Monday report | **Report** (not a failure) |

### Audit notice (R2)

When a PR gets `deployed` or `deployed-with-issues` without an earlier `approved`, and it is not `emergency`, the Action:
1. adds the label `audit-notice`;
2. comments on the PR, mentioning the `security` team, with the facts (who, when, what order);
3. shows it on the dashboard under **Audit notices**.

Security reviews it and documents the outcome in the PR (a comment starting `Audit review:`). The notice stays until then. It does not block the merge in phase 1.

## 4. Planned versus actual

Delaying a change that cannot be made in its window is fine. What matters is that the record says so.

- If **Executed on** falls outside the planned window, the merge gate requires **Deviation from plan** to say why. The field may say "none" only when the time is inside the window.
- A change that will not make its window should be re-planned before the window ends: edit the planned times and add a short comment. The history keeps the change.

## 5. Monday report

Every Monday at 12:00 UTC a scheduled workflow opens an issue titled **Monday change report YYYY-MM-DD**, mentioning the `security` team, listing:
- **Overdue:** planned window ended last week (Mon to Sun) and the PR is not merged;
- **Made but not closed:** labeled `deployed` or `deployed-with-issues` and still open;
- **Audit notices** still open.

The issue is the email. The same data appears on the dashboard.

## 6. Dashboard additions

- **Definitions** panel (section 1), always visible.
- **Overdue** and **Audit notices** tabs, and a "planned in the next 48 hours" list.
- Times shown in UTC, with a local-time toggle (CT, ET).

## 7. Open questions

1. **Stamping the file vs. stale approvals.** An Action that writes "Approved by" into the file is a new commit on the PR branch. That commit dismisses the approving review (the repository dismisses stale reviews), and commits pushed with the default token do not re-run the checks. Options: (a) require the approver to add the `approved` label first, let the Action stamp, then submit the review (works, but the order must be taught); (b) use a GitHub App token so the checks re-run; (c) stamp the same facts into a PR comment and the dashboard JSON, and leave the file for the human-only fields. **Recommended: (a) plus (b).**
2. **Who gets audit notices:** the `security` team only, or also `admin`?
3. **Window length:** is there a maximum (for example 24 hours), or any length?
4. **Emergency justification:** a free-text section, or a required set of fields (what was happening, why it could not wait, who agreed)?
5. **Phase 3 blocking:** when R2 becomes blocking, who may override, and how is that recorded?

## 8. Build order

1. **Phase 1:** definitions page, structured UTC fields in the template and checks (R1), emergency justification (R3), audit notice (R2).
2. **Phase 2:** Action stamps for Approved and Marked deployed (R4), Deviation check (R5), Monday report (R6).
3. **Phase 3:** the change-request dashboard with Definitions, Overdue and Audit notices.
4. **Phase 4:** make R2 blocking, and make the gates required checks on `main`.
