# Exercise 3: Branch, edit and open a pull request

**Time:** 20 minutes. **Goal:** turn your change request from Exercise 2 into a pull request.

## Steps

1. Create a branch named `change/<issue-number>-password-policy`.
2. Edit `policies/acceptable-use.md` section 3.3 to match your request.
3. Update the header: **Version** (is this a major change?) and **Effective date**.
4. Add a **Revision history** row referencing your issue number.
5. Update the row for this policy in `POLICY_REGISTER.md`.
6. Commit to your branch with a descriptive message.
7. Open a pull request. Complete the template and include `Closes #<issue-number>`.
8. Tick the **Author checklist** boxes.
9. Open **Files changed** and review your own diff. Is there anything you did not intend to change?

## Common mistakes

- Committing straight to `main` (this should be blocked; if it isn't, tell the facilitator).
- Forgetting the revision-history row.
- Changing several unrelated things in one PR.
