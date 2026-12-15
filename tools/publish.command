#!/bin/bash
# Publishes this folder to github.com/shanealvin1904/kosaksi.co and tags the version in app.py,
# which makes GitHub build the installers and publish the release that every kosaksi.co updates from.
cd "$(dirname "$0")/.."
LOG=tools/publish-log.txt
{
export GIT_TERMINAL_PROMPT=0
V=$(python3 -c "import re;print(re.search(r'APP_VERSION = \"([^\"]+)\"', open('app.py').read()).group(1))")
echo "version: $V"
echo "git: $(git --version 2>&1)"
if [ -f tools/github-build.yml ]; then mkdir -p .github/workflows && mv -f tools/github-build.yml .github/workflows/build.yml; fi
HELPER=""
if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then HELPER='!gh auth git-credential'; echo "using GitHub CLI login"; fi
[ -d .git ] || git init -q -b main
git config user.name >/dev/null || git config user.name "shanealvin1904"
git config user.email >/dev/null || git config user.email "149178754+shanealvin1904@users.noreply.github.com"
git add -A
git commit -q -m "kosaksi.co $V" && echo "committed"
git tag -f "v$V" >/dev/null && echo "tagged v$V"
git remote get-url origin >/dev/null 2>&1 || git remote add origin https://github.com/shanealvin1904/kosaksi.co.git
if [ -n "$HELPER" ]; then C=(-c "credential.helper=" -c "credential.helper=$HELPER"); else C=(); fi
git "${C[@]}" push -u origin main 2>&1 && git "${C[@]}" push -f origin "v$V" 2>&1 && echo "RESULT: PUSHED" || echo "RESULT: PUSH FAILED"
echo "files in the commit: $(git ls-files | wc -l)"
} > "$LOG" 2>&1
