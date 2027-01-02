#!/bin/bash
# wait.sh part first last : films and waits at most 9.5 min
cd /tmp/w/video; if ! pgrep -f "python3 play.py" >/dev/null; then (timeout 3000 ./go.sh "$@" >/dev/null 2>&1 &); sleep 4; fi
for i in $(seq 110); do sleep 5; pgrep -f "python3 play.py" >/dev/null || break; done; grep -v "OFF\| on .* L[0-9]\|^  *\(File\|~\|\^\)\|run from" log.txt | cut -c1-170 | tail -${T:-40}
