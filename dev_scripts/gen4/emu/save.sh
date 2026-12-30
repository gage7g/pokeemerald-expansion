#!/bin/bash
# commit everything in worktree $1 with message $2 and back it up to GitHub (branch backup/$1 only)
cd /home/claude/wt/$1 || exit 1; git add -A
git commit -q -m "$2" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01KGpa8NqhJsMEtHaJckRppa"
git push -q -f origin HEAD:refs/heads/backup/$1 && git log --oneline -1 && echo SAVED ON GITHUB
