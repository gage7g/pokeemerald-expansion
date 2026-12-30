#!/bin/bash
# real FireRed build of worktree $1, ROM + symbols to /tmp/w/$1
n=$1; D=/home/claude/wt/$n; [ $n = main ] && D=/home/claude/pokeemerald-expansion; W=/tmp/w/$n; mkdir -p $W/out; L=$W/build.log; cd $D || exit 1
exec 9>/tmp/w/build.lock; flock 9
make firered -j$(nproc) > $L 2>&1; r=$?
grep -n "error:\|undefined ref\|Error\|\*\*\*\|warning:" $L | cut -c1-250 | head -20
if [ $r = 0 ]; then cp pokefirered.gba $W/new.gba && mv $W/new.gba $W/test.gba; arm-none-eabi-nm pokefirered.elf > $W/syms.txt; echo BUILD OK; else tail -5 $L; echo BUILD FAILED; fi
