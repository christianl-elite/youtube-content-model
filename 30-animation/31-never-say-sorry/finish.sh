#!/bin/bash
# finish.sh: compose four slices in parallel, join them, check frame spacing
set -e; rm -f seg/*; pids=()
for r in 00000,670 00670,1340 01340,2000 02000,2657; do RANGE=$r python compose.py shots_b final mix_b.wav seg/${r%,*}.mp4 & pids+=($!); done; for p in "${pids[@]}"; do wait $p; done
for f in seg/0*.mp4; do echo "file '$PWD/$f'"; done > seg/list.txt
ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -i mix_b.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart episode.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,avg_frame_rate -of csv episode.mp4
ffprobe -v error -select_streams v -show_entries packet=pts_time -of csv=p=0 episode.mp4 | sort -n | awk 'NR>1{d=$1-p; if(d<.0325||d>.0342){n++}}{p=$1}END{print "frame spacing errors:", n+0, "frames:", NR}'
ffmpeg -v error -y -i episode.mp4 -vf "fps=1,scale=150:-1,tile=15x6" -frames:v 1 sheetf.png
