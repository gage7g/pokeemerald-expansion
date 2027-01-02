#!/bin/bash
# vsheet.sh in.mkv out.png every_seconds cols
cd /tmp/w/video; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); n=$(python3 -c "import math;print(math.ceil($d/$3))"); r=$(python3 -c "import math;print(math.ceil($n/$4))")
ffmpeg -y -v error -i "$1" -vf "fps=1/$3,scale=240:160:flags=neighbor,drawtext=text='%{eif\:n*$3\:d}':fontcolor=yellow:box=1:boxcolor=black:fontsize=14,tile=$4x$r:padding=2" -frames:v 1 "$2"; echo "$1 $d s"
