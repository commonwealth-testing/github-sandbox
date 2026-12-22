# Exercise 6: The change record lifecycle

**Time:** 30 minutes, in pairs. **Goal:** practice the process for changes that are *made* outside the repo (DNS, firewall, cloud settings), which differs from a policy change.

## How it differs from a policy change

| | Policy change (Exercises 1 to 5) | Change record |
|---|---|---|
| The PR contains | An edit to an existing policy | A **new file** under `changes/<year>/` |
| Approval is | A GitHub review, at the end | The label `approved`, **before** the work |
| Merging means | The new policy is active | The change was made, verified and recorded |
| PR stays open | Briefly | Until the change is made and written up |

## Statuses

| State of the PR | Label |
|---|---|
| Draft | none (being written) |
| Open, review requested | none |
| Approved, not yet made | `approved` |
| Made | `deployed` |
| Made, something went wrong | `deployed-with-issues` |
| Made, then rolled back or undone | `reverted` |
| Merged | closed |

Only one status label is set at a time. The label for the type is `standard`, `normal` or `emergency`.

## Steps (author = Partner A, approver = Partner B)

1. **A:** Read `changes/_example-tls-1-3.md`. Then copy `changes/_template.md` to `changes/2026/<date>-<short-name>.md` (in the web editor: create a new file with that path).
2. **A:** Fill in every section for a made-up change, for example "Block port 23 on the office firewall". Write the exact values before and after.
3. **A:** Commit to a new branch and open a pull request. Use the change-record description: add `?template=change-record.md` to the "compare" URL. Add the label for the type. Open it as a **draft** while you are still writing.
4. **A:** Mark it **Ready for review**. Look at the checks: **required sections** should pass, while **approval gate** and **merge gate** fail. They are meant to.
5. **B:** Review the file, especially **Verification** and **Rollback**. Submit **Review changes → Approve**, then add the label **`approved`**. Check that the **approval gate** now passes.
6. **A:** Try to set `approved` yourself on someone else's request. Notice the gate rejects it. Try to merge: the **merge gate** is still red.
7. **A:** "Make" the change. Fill in **Approval and execution** (who, when, result, evidence) and **Post-deployment**. Swap the label to **`deployed`**.
8. **B:** Check the write-up. The merge gate should now pass. **Squash and merge.**

## Variations

- **Something went wrong:** use `deployed-with-issues` instead of `deployed`. The merge gate blocks until the issues are resolved and the label becomes `deployed`.
- **It was undone:** if the change was made and then rolled back, record why in *Post-deployment* and use the label `reverted`. The rollback steps are already in the record.
- **Emergency:** make the change first, then open the PR within one business day, with the type set to `emergency` and the real times.

## Discussion

- Why is approval before the work, while for policy it comes at the end?
- Why must an approver other than the author set the label once two approvers exist?
