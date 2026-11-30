#!/usr/bin/env bash
# Push a log file to the ci-logs branch (readable with git when the Actions API is not available).
set -u
f="$1"; dest="logs/${GITHUB_SHA:0:7}/$2.log"
git config --global user.name "github-actions[bot]"; git config --global user.email "41898282+github-actions[bot]@users.noreply.github.com"
rm -rf /tmp/logs && git clone -q --depth 1 --branch ci-logs "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" /tmp/logs 2>/dev/null || {
  mkdir -p /tmp/logs && cd /tmp/logs && git init -q && git checkout -q -b ci-logs && git remote add origin "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"; cd - >/dev/null; }
mkdir -p "/tmp/logs/$(dirname "$dest")"; tail -c 200000 "$f" > "/tmp/logs/$dest"
cd /tmp/logs && git add -A && git commit -qm "log $dest"
for k in 1 2 3 4 5 6; do git pull -q --rebase origin ci-logs 2>/dev/null; git push -q origin HEAD:ci-logs && exit 0; sleep $((RANDOM % 10 + k * 3)); done
