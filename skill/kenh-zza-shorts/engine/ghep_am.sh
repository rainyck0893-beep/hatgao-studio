#!/bin/bash
# ghep_am.sh nhac.wav video.mp4 ra.mp4 : loudnorm 2 lượt -14 LUFS rồi ghép (giữ nguyên hình)
J=$(ffmpeg -i "$1" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -loglevel error -i "$2" -i "$1" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=44100" -c:a aac -b:a 256k -shortest -movflags +faststart "$3"
