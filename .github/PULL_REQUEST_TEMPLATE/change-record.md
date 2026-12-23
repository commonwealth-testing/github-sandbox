## Change request

<!-- One pull request is one change request. The PR number is its number. The record is the file you add under changes/<year>/ (copy changes/_template.md). Definitions of the types: docs/change-types.md. Step by step: docs/exercises/06-change-record-lifecycle.md -->

- **System:** <!-- e.g. Cloudflare, Microsoft 365, DNS, firewall, other -->
- **Type:** <!-- standard / normal / emergency. Add the same label to this PR -->
- **Planned window (UTC):** <!-- e.g. 2026-12-23 18:00 UTC to 2026-12-23 20:00 UTC (at most 72 hours) -->
- **Related:** <!-- a ticket or another change request -->

## Checklist

- [ ] The file has every section, and the planned start and end are in UTC (the check will say what is wrong).
- [ ] The Type line matches the label on this PR.
- [ ] No passwords, tokens, keys or customer data anywhere in the file or in screenshots.
- [ ] The rollback has been read by the reviewer.
- [ ] Approved: the label `approved` is set (this approves the plan, and the PR stays open). Do not edit the file after approval; a new commit clears the approval.
- [ ] After the change: a comment starting with `/executed` is posted, and the label is `deployed` (or `deployed-with-issues`). Then this PR is merged.
