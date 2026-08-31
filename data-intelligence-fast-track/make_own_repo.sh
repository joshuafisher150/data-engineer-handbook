#!/usr/bin/env bash
# Split this folder out into its own standalone git repository and push it to GitHub.
#
#   bash make_own_repo.sh [repo-name]
#
# Requires the GitHub CLI, authenticated:
#   gh auth login      (see SETUP.md §2)
#
# The repo is created PRIVATE. It currently contains a target-employer analysis and
# interview strategy, which you do not want indexed while you are interviewing. Make it
# public later, after removing those files:
#   gh repo edit --visibility public --accept-visibility-change-consequences

set -euo pipefail

REPO_NAME="${1:-data-intelligence-fast-track}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$HERE"

if [ -d .git ]; then
    echo "This folder is already a git repository. Nothing to do."
    echo "To push it:  git remote add origin <url> && git push -u origin main"
    exit 0
fi

echo "==> Initializing a new repository in $HERE"
git init -b main
git add .
git commit -m "Initial commit: data engineering fast track curriculum and capstone scaffold"

if command -v gh >/dev/null 2>&1; then
    if gh auth status >/dev/null 2>&1; then
        echo "==> Creating GitHub repo '$REPO_NAME' (private) and pushing"
        gh repo create "$REPO_NAME" --private --source=. --remote=origin --push
        echo
        echo "Done. Open it with:  gh repo view --web"
    else
        echo
        echo "gh is installed but not authenticated. Run:"
        echo "    gh auth login"
        echo "then re-run this script, or push manually:"
        echo "    gh repo create $REPO_NAME --private --source=. --remote=origin --push"
    fi
else
    echo
    echo "GitHub CLI not found. Install it (see SETUP.md §2), or create the repo in the"
    echo "browser and then:"
    echo "    git remote add origin git@github.com:<you>/$REPO_NAME.git"
    echo "    git push -u origin main"
fi
