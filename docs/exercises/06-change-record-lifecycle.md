# Exercise 6: The change record lifecycle

**Time:** 30 minutes, in pairs. **Goal:** practice the process for changes that are *made* outside the repo (DNS, firewall, cloud settings), which differs from a policy change.

Definitions of the types and statuses are in [docs/change-types.md](../change-types.md). The rules behind the checks are in [docs/change-record-rules.md](../change-record-rules.md).

## How it differs from a policy change

| | Policy change (Exercises 1 to 5) | Change record |
|---|---|---|
| The PR contains | An edit to an existing policy | A **new file** under `changes/<year>/` |
| Approval is | A GitHub review, at the end | The label `approved` **and** a review, **before** the work. It approves the **plan** |
| Merging means | The new policy is active | The change was made, verified and recorded |
| PR stays open | Briefly | Until the change is made and reported |

## Three rules to remember

1. **All times are UTC**, like `2026-12-23 18:00 UTC`, and a planned window is at most 72 hours.
2. **The file is the approved plan. Do not edit it after approval.** A new commit clears the approval. What happens after approval goes in a comment (the completion report), which never affects the approval.
3. **Approve first, then make the change.** If a change is marked `deployed` before it was approved (and it is not an emergency), an `audit-notice` is added and Security reviews it.

## Steps (author = Partner A, approver = Partner B)

1. **A:** Read `changes/_example-tls-1-3.md`. Then copy `changes/_template.md` to `changes/2026/<date>-<short-name>.md` (in the web editor: create a new file with that path).
2. **A:** Fill in every section for a made-up change, for example "Block port 23 on the office firewall". Write the planned start and end in UTC. Leave the *Emergency justification* section as it is.
3. **A:** Commit to a new branch and open a pull request using the change-record description (add `?template=change-record.md` to the "compare" URL). Add the **type label** (`standard` or `normal`) that matches the Type line in your file.
4. **A:** Look at the checks. **required sections** should pass. If it fails, read the message: it says which rule you broke. **approval gate** and **merge gate** fail for now, on purpose.
5. **B:** Review the file, especially **Verification** and **Rollback**. Submit **Review changes → Approve**, then add the label **`approved`**. The **approval gate** should pass.
6. **A:** "Make" the change. Post a comment that starts with `/executed` and lists the result, with the time in UTC (see the end of the template). Then add the label **`deployed`**.
7. **A or B:** The **merge gate** should now pass. **Squash and merge.**

## Variations to try

- **Broken rules (do these on a throw-away PR):**
  - Write a planned time as `6pm ET`. Read the error.
  - Make the window 5 days long. Read the error.
  - Set the Type line to `normal` but the label to `standard`.
- **Audit notice:** on a new PR, add `deployed` **before** `approved`. Watch the `audit-notice` label and the comment that mentions Security appear.
- **Emergency:** set the type to `emergency` (file and label). The justification fields become required, and approval can come after the work, but the audit notice is not raised.
- **Something went wrong:** use `deployed-with-issues` instead of `deployed`. The merge gate blocks until it is resolved and the label is `deployed`.
- **It was undone:** if the change was made and then rolled back, say why in the completion report and use the label `reverted`.

## Discussion

- Why is approval before the work for a change record, but at the end for a policy?
- Why does editing the file after approval clear the approval, while a comment does not?
- Why does the emergency type need a written justification?
