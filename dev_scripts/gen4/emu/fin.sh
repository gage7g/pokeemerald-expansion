#!/bin/bash
# fin.sh file : checks a finished video
cd /tmp/w/video/show; ls -la $1; ffprobe -v error -show_entries stream=codec_name,duration -of compact $1; ffmpeg -nostdin -i $1 -vf "blackdetect=d=2.5:pix_th=0.05,freezedetect=n=0.001:d=5" -af volumedetect,silencedetect=n=-50dB:d=4 -f null - 2>&1 | grep -oE "(mean|max)_volume.*|black_start.*|freeze_(start|duration).*|silence_(start|duration).*"
