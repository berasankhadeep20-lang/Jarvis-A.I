#!/bin/bash
# Run this script in your local terminal to push to GitHub
# You'll need a GitHub Personal Access Token (PAT)
# Get one at: https://github.com/settings/tokens (check 'repo' scope)

REPO_URL="https://github.com/berasankhadeep20-lang/Jarvis-A.I.git"

echo "=== JARVIS GitHub Push Script ==="
echo ""
echo "Step 1: Navigate to your project folder"
echo "Step 2: Run these commands:"
echo ""
echo "  git init"
echo "  git branch -m main"
echo "  git add ."
echo "  git commit -m 'v2.0.0 — major debug pass + accessibility improvements'"
echo "  git remote add origin $REPO_URL"
echo "  git push -u origin main"
echo ""
echo "When prompted for password, paste your GitHub PAT (not your GitHub password)."
echo "Generate PAT at: https://github.com/settings/tokens"
