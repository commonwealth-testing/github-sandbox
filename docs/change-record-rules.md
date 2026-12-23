# Change record rules (specification)

Status: **draft for review (revised after discussion).** Nothing in this document is enforced yet. It records the decisions made so far, how each will be enforced, and the open questions. Build order is at the end.

## 0. Principles

- **The file is the approved plan.** It is written before approval and does not change afterwards. Approval (the `approved` label plus a review) approves the plan.
- **The PR timeline is the history.** Everything after approval (approval stamps, the completion report, notes, updates) is a PR comment. Comments and labels never affect an approval; only a new commit does, which is correct, because that means the plan changed.
- **The export bundle is the durable record.** When the PR merges, an Action bundles the file, the review and label events, the sticky comment and the completion report into one JSON file.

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

### Where each fact lives

| Fact | Where | Written by |
|---|---|---|
| Planned start and end (UTC) | **File** | Requester |
| Emergency justification (what was happening, why it could not wait, Jira issue) | **File** (required when `emergency`) | Requester |
| What, why, exact change, risk, verification, rollback | **File** | Requester |
| Opened, approved (label), approving review, marked deployed (by and when, UTC) | **Sticky comment** | Action, from label and review events |
| Executed by, Executed on (UTC), Result, Evidence, Verification results, Issues found, Deviation from plan, Follow-ups | **Completion report** (a comment) | Person who made the change |

The file has no Approved by, Executed on or Post-deployment sections. The template points to the PR for them.

### Completion report

After making the change, the executor posts one comment that starts with `/executed`. The Action reads it, checks it, and copies it into the sticky comment:

```
/executed
Executed on (UTC): 2026-12-23 15:10
Result: as planned
Evidence: link to the audit log entry
Verification results: checks 1 and 2 passed
Issues found: none
Deviation from plan: none
Follow-ups: none
```

An invalid report (bad time format, missing field) gets a reply from the Action saying what to fix. Posting a corrected `/executed` replaces the earlier one in the sticky comment; the earlier comments stay in the timeline.

## 3. Rules and what happens when they are broken

| # | Rule | Enforced by | When broken |
|---|---|---|---|
| R1 | Planned start and end are present, in UTC format, end after start, and no more than 72 hours apart (not for `emergency`) | `required sections` check | **Check fails** |
| R2 | A non-emergency change is approved before it is marked `deployed` | Action on label events | **Audit notice** (phase 1). Becomes a blocking failure later (phase 3) |
| R3 | An `emergency` change has the justification fields: what was happening, why it could not wait, Jira issue (or "none") | `required sections` check (`.github/scripts/check_record.py`) | **Check fails** |
| R4 | Approval and deployed stamps are written to the sticky comment by the Action | Action | n/a |
| R5 | If Executed on is outside the planned window, Deviation from plan says why ("none" only when inside the window) | Action on the report, and merge gate | **Report rejected / check fails** until documented |
| R7 | A valid completion report exists before merging | Merge gate | **Check fails** |
| R6 | Every change planned last week and not yet deployed and closed is reported | Monday report | **Report** (not a failure) |

### Audit notice (R2)

When a PR gets `deployed` or `deployed-with-issues` without an earlier `approved`, and it is not `emergency`, the Action:
1. adds the label `audit-notice`;
2. comments on the PR, mentioning the `security` team, with the facts (who, when, what order);
3. shows it on the dashboard under **Audit notices**.

Security reviews it and documents the outcome in the PR (a comment starting `Audit review:`). The notice stays until then. It does not block the merge in phase 1.

## 4. Planned versus actual

Delaying a change that cannot be made in its window is fine. What matters is that the record says so.

- If **Executed on** in the completion report falls outside the planned window, the report must say why in **Deviation from plan**. The field may say "none" only when the time is inside the window.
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

## 7. Decisions and open questions

**Decided**
- Approval stamps go in a sticky PR comment, not the file (no commits, so no stale approvals and no token problem).
- The file is the plan only. Execution facts go in a completion report comment.
- The export bundle is a workflow artifact in the sandbox. In production it goes to R2 through the Worker.
- **Anyone may post a completion report**, meaning anyone who is a member or collaborator of the organization (the Action checks the commenter's association). Because the sandbox repo is public, comments from other GitHub users are ignored.
- **Edited comments are ignored.** The Action records a report as it read it when it was first posted. A correction is a new `/executed` comment.
- **`/executed` also applies the `deployed` label.** The bot sets the label, and the sticky comment names the person who posted the report. The audit-notice rule (R2) therefore compares the time of the `/executed` comment with the time of the `approved` label.

- **Audit notices go to the `security` team.**
- **Maximum planned window: 72 hours** (a weekend-long window). `emergency` changes are exempt, because their times are the real times.
- **Emergency justification uses required fields:** *What was happening*, *Why it could not wait*, and *Jira issue* (a link, or "none"). The first two must be non-empty.
- **Security can override** the audit-notice block once it becomes blocking (phase 4).
- **Sandbox artifact retention** (up to 90 days) is acceptable.

**Open**
1. **Override details (phase 4).** How is an override recorded, and may the person who made the change override their own notice? See the suggestions below.

## 8. Build order

1. **Phase 1 (built, merged):** definitions page, structured UTC fields in the template and checks (R1), emergency justification (R3), audit notice (R2), template without the approval and post-deployment sections.
2. **Phase 2 (built):** sticky comment (R4), completion report parser (R5, R7), Monday report (R6).
3. **Phase 3:** export bundle on merge, then the change-request dashboard with Definitions, Overdue and Audit notices.
4. **Phase 4:** make R2 blocking, and make the gates required checks on `main`.
