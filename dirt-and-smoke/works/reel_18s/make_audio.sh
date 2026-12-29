#!/bin/sh
# 曲の 246.1 秒から 18.2 秒を切り出す（最後だけ短く消す）。 sh make_audio.sh 出力.wav
cd "$(dirname "$0")" && ffmpeg -v error -y -ss 246.1 -t 18.2 -i ../../assets/audio/somniphobia.mp3 -af "afade=t=in:d=0.04,afade=t=out:st=17.75:d=0.42" "$1"
