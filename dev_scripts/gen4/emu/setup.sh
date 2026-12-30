#!/bin/bash
# fresh cloud machine: install the tools, build the game once, make the test folder of the main tree
set -e
which arm-none-eabi-gcc rsync >/dev/null 2>&1 && [ -d /usr/include/mgba ] || { apt-get update -q; apt-get install -y -q gcc-arm-none-eabi libnewlib-arm-none-eabi binutils-arm-none-eabi libmgba-dev rsync libpng-dev build-essential pkg-config; } >/tmp/apt.log 2>&1
cd "$(dirname "$0")"; mkdir -p /tmp/w/main/out /home/claude/wt; gcc -O2 -o /tmp/w/main/gba gba.c -lmgba -lpng; cp sheet.py tour.py boot.txt /tmp/w/main/; chmod +x *.sh; ./wtbuild.sh main
