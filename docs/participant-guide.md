# Participant Guide

You will practice the same steps we use for real policy changes, on fictional policies. You can do everything in the **GitHub web interface**. No software installation is needed.

## Before you start

- You have a GitHub account and have accepted the invitation to the `commonwealth-testing` organization.
- You can open the sandbox repository.

## The five-step flow

### 1. Raise a change request
**Issues → New issue → Policy Change Request.** Fill in every field. A good request quotes the current wording, gives the exact proposed wording, and states the reason.

### 2. Create a branch
On the repository's main page, click the branch dropdown (it says `main`), type a new name such as `change/12-password-length`, and choose **Create branch**.

### 3. Edit the policy
Open the file in `policies/`, click the pencil icon, and make the change. Then also:
- update **Version** and **Effective date** in the header table
- add a row to **Revision history**
- update the row in `POLICY_REGISTER.md`

Commit to your branch (not `main`) with a clear message, for example `Increase minimum password length to 14 (#12)`.

### 4. Open a pull request
GitHub shows a **Compare & pull request** banner. Click it, complete the template, and write `Closes #12` so the issue closes automatically on merge.

### 5. Review and merge
The policy owner is requested automatically. Reviewers can comment on individual lines, **Request changes**, or **Approve**. Once approved, the PR is merged (squash merge) and the branch is deleted.

## Versioning rules

| Kind of change | Example | New version |
|---|---|---|
| Typo or formatting | Fix spelling | no version change |
| Clarification, no change to obligations | Reword for clarity | +0.1 (1.2 → 1.3) |
| Change to a rule or obligation | 90 → 60 day password change | next major (1.2 → 2.0) |

## Tips

- Keep each PR to **one** change request.
- Write the PR title so someone reading the history understands it.
- Use the **Files changed** tab to review your own work before asking others.
- If you make a mistake, just commit a fix to the same branch. Nothing is lost.

Next: [Exercise 1](exercises/01-explore-and-read-history.md).
