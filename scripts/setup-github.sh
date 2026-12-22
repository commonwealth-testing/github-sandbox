#!/usr/bin/env bash
# One-time setup for the sandbox repo. Review before running; it changes GitHub settings.
# Usage: ./scripts/setup-github.sh [org/repo]
set -euo pipefail

REPO="${1:-commonwealth-testing/github-sandbox}"

echo "Configuring $REPO"

# Labels
gh label create change-request --repo "$REPO" --color 0E8A16 --description "Proposed policy change" --force
gh label create minor           --repo "$REPO" --color C5DEF5 --description "Wording or clarification"  --force
gh label create moderate        --repo "$REPO" --color FBCA04 --description "Rule change for some staff" --force
gh label create major           --repo "$REPO" --color D93F0B --description "Rule change for everyone"   --force
gh label create exercise        --repo "$REPO" --color 5319E7 --description "Training exercise"           --force

# Branch protection on main: PR required, 1 approval, code-owner review, no direct pushes.
gh api -X PUT "repos/$REPO/branches/main/protection" --input - <<'JSON'
{
  "required_status_checks": null,
  "enforce_admins": false,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "require_code_owner_reviews": true,
    "dismiss_stale_reviews": true
  },
  "restrictions": null
}
JSON

# Repo settings: squash merges only, delete branches after merge.
gh api -X PATCH "repos/$REPO" \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -F delete_branch_on_merge=true >/dev/null

echo "Done."
