#!/bin/bash
# new worker worktree $1 at the main tree's HEAD, with the main tree's warm build
n=$1; M=/home/claude/pokeemerald-expansion; D=/home/claude/wt/$n; W=/tmp/w/$n; mkdir -p /home/claude/wt $W/out
[ -e $D ] && { echo exists; exit 1; }
git -C $M worktree add -q --no-checkout --detach $D HEAD && rsync -a --exclude .git $M/ $D/ && cd $D && git reset -q && git checkout -q -- . ; git status --short | head -5
for f in gba sheet.py tour.py boot.txt; do cp /tmp/w/main/$f $W/; done; cp /tmp/w/main/test.gba /tmp/w/main/syms.txt $W/ 2>/dev/null; echo ready $D $W
