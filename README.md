# Policy Change Sandbox

A safe, fictional practice repository for learning how we manage **change requests and policy documentation** with GitHub pull requests.

> Everything here is made up. Break things, make mistakes, and experiment. Nothing in this repo is a real policy.

## Why we use pull requests for policy

| Need | How GitHub answers it |
|---|---|
| Know *what* changed | The pull request "Files changed" diff shows every edited line |
| Know *why* it changed | The linked change-request issue and PR description |
| Know *who* approved it | Required reviews, recorded permanently |
| Know *when* it took effect | The merge date and the policy's version table |
| Be able to go back | Full Git history; any change can be reverted |

## The process at a glance

```
Change Request (Issue) → Branch → Edit policy → Pull Request → Review → Approval → Merge → Published
```

1. **Raise** a change request using the *Change Request* issue form.
2. **Branch** from `main` (`change/<issue-number>-short-description`).
3. **Edit** the policy file and bump its version and revision history.
4. **Open a pull request** that links the issue (`Closes #12`).
5. **Review**: the policy owner (via CODEOWNERS) is requested automatically.
6. **Approve and merge** once all checks on the PR template are satisfied.

## Repository layout

```
policies/            The sample policy documents (the "source of truth")
docs/
  participant-guide.md   Start here if you are practicing
  facilitator-guide.md   For whoever runs the session
  exercises/             Six hands-on exercises, easiest first
  glossary.md            Plain-language Git/GitHub terms
.github/
  ISSUE_TEMPLATE/        Change request form
  PULL_REQUEST_TEMPLATE.md
  CODEOWNERS             Who must approve changes to which policy
scripts/
  setup-github.sh        One-time repo setup (labels, branch protection)
changes/                 Change records (a second process; see Exercise 6)
POLICY_REGISTER.md       Index of all policies, owners, versions, review dates
```

## Two processes

| Process | For | Merge means |
|---|---|---|
| **Policy change** | Edits to documents in `policies/` | The new policy is active |
| **Change record** | Changes made elsewhere (DNS, firewall, cloud settings), recorded as a file in `changes/` | The change was made, verified and recorded |

## Getting started

1. Read [docs/participant-guide.md](docs/participant-guide.md).
2. Work through the exercises in [docs/exercises/](docs/exercises/) in order.
3. Stuck on a term? See the [glossary](docs/glossary.md).

Facilitators: see [docs/facilitator-guide.md](docs/facilitator-guide.md).
