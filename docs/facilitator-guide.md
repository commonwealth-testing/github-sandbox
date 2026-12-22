# Facilitator Guide

## Session plan (about 90 minutes)

| Time | Activity |
|---|---|
| 0:00 | Why we use pull requests for policy (README table, 5 min) |
| 0:05 | Live demo of the five-step flow on a small typo fix (10 min) |
| 0:15 | Exercise 1: Explore and read history |
| 0:25 | Exercise 2: Raise a change request |
| 0:35 | Exercise 3: Branch, edit, open PR |
| 0:55 | Exercise 4: Peer review (in pairs) |
| 1:15 | Exercise 5: Merge and revert |
| 1:25 | Debrief: what would you change? |

## One-time setup

1. Confirm the `commonwealth-testing` organization exists and you are an owner.
2. Teams used by `CODEOWNERS` (all need **Write** access to the repo): `security` (IT and Security staff, owns the Acceptable Use Policy), `ceo` (owns Remote Work and Data Retention) and `admin` (Chief Administrative Officer, alternate approver on everything). Any listed owner can approve, so make sure every PR has an eligible reviewer who is **not** its author. For practice sessions, add participants to all three teams. In real use, each team contains the people in that role.
3. Create the repo (private) and push this folder to it.
4. Run `./scripts/setup-github.sh commonwealth-testing/<repo-name>` to create labels and branch protection.
5. Invite participants with **Write** access.

## Between sessions: reset

Participants' merged exercise PRs change the policies. To restore the starting state, either:
- revert the exercise merges on `main`, or
- tag the initial commit `baseline` and reset a fresh copy from it (recommended: use **Use this template** after marking the repo a template).

## Things that commonly go wrong

| Symptom | Cause / fix |
|---|---|
| Participant can't find "Create branch" | They are on a file page; return to the repo root |
| "Review required" but nobody is assigned | The CODEOWNERS team doesn't exist or has no members |
| Author can't approve their own PR | Expected; GitHub blocks self-approval |
| Edited `main` directly | Branch protection missing; re-run setup script |
| Merge conflict | Two participants edited the same policy; show the conflict editor as a bonus lesson |

## Extension ideas

- Add a GitHub Action that checks every changed policy also changes its revision history.
- Have a participant propose a brand-new policy.
- Introduce a deliberate conflict between two simultaneous PRs.

## Two-account live demo script

Use two browser profiles (or one normal and one private window): **Author** = `krobinson-cwg`, **Reviewer** = `robinsonkw`. Both are in the `security` and `admin` or `ceo` teams, so each can approve the other's work. About 10 minutes.

1. **Author:** open a change request issue (Issues → New → Policy Change Request) to change the Remote Work Policy's core hours, and note the issue number.
2. **Author:** create branch `change/<n>-core-hours`, edit `policies/remote-work.md` section 3.2, bump the version to 2.1 (clarification) or 3.0 (rule change), add a revision-history row, update `POLICY_REGISTER.md`, and commit.
3. **Author:** open a pull request with `Closes #<n>`. Point out that the code owners were requested automatically.
4. **Author:** try to merge. Show that the merge is **blocked** (review required).
5. **Author:** try to approve their own PR. Show that GitHub **does not allow it**.
6. **Reviewer:** open the PR, use **Files changed**, leave a line comment and a suggested edit, then choose **Request changes**.
7. **Author:** accept the suggestion (**Commit suggestion**) and resolve the conversation. Show that the new commit dismisses the stale review.
8. **Reviewer:** **Approve**.
9. **Author:** **Squash and merge**. Show that the issue closed, the branch was deleted, and the file's History shows both people.
10. **Either:** click **Revert** on the merged PR to show that nothing is ever lost.

Tip: reset to the `baseline` tag afterwards (see "Between sessions: reset").
