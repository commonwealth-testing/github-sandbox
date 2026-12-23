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
gh label create approved             --repo "$REPO" --color 0E8A16 --description "Change request approved, not yet made" --force
gh label create deployed             --repo "$REPO" --color 1D76DB --description "Change made and written up"          --force
gh label create deployed-with-issues --repo "$REPO" --color FBCA04 --description "Change made, but with issues"        --force
gh label create reverted             --repo "$REPO" --color B60205 --description "Change made, then rolled back"      --force
gh label create standard             --repo "$REPO" --color C5DEF5 --description "Routine, low risk change"           --force
gh label create normal               --repo "$REPO" --color BFD4F2 --description "Change that needs review first"     --force
gh label create emergency            --repo "$REPO" --color D93F0B --description "Made first, recorded within a day"  --force
gh label create documentation        --repo "$REPO" --color EDEDED --description "Changes the repo's own files only"  --force
gh label create audit-notice         --repo "$REPO" --color B60205 --description "A rule was broken; Security reviews and documents it" --force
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
