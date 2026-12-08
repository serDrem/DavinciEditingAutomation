#!/bin/zsh
# Wait for a Resolve 4K master render, compress it to full-resolution HEVC, and verify.
#
#   zsh compress_export.sh MASTER.mp4 "OUT.mp4" [MBIT_AT_4K]
#
# MBIT_AT_4K is the video rate for a 3840x2160 file, default 25. Other sizes scale by pixel count.
# Run it in the background right after render start: it polls until ffprobe can read the
# master (mp4s are only readable once Resolve finishes), then encodes with Apple's hardware
# HEVC encoder (fast), tags it hvc1 so QuickTime/Photos/iPhone play it, and puts the index first
# (faststart) so it starts playing quickly. Prints both files' streams, sizes and durations,
# plus an SSIM sample (1.0 = identical; ~0.95+ looks the same at 4K) and integrated loudness
# of each. It does NOT delete the master: do that yourself once you've looked at the numbers.
set -u
SRC="$1"; DST="$2"; MB4K="${3:-25}"
for i in $(seq 1 720); do   # up to 60 min
  [ -f "$SRC" ] && ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC" >/dev/null 2>&1 && break
  sleep 5
done
sleep 5
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of compact "$SRC" || { echo "MASTER NOT READABLE"; exit 1; }
# MB4K Mbit/s at 3840x2160, scaled by pixel count for other sizes (never below 2 Mbit/s)
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$SRC")
BR=$(python3 -c "w,h=map(int,'$WH'.split(',')[:2]); print(max(2000, round($MB4K*1000*w*h/(3840*2160))))")
echo "encoding at ${BR} kbit/s"
ffmpeg -loglevel error -y -i "$SRC" -map 0:v:0 -map 0:a:0 \
  -c:v hevc_videotoolbox -b:v ${BR}k -maxrate $((BR*10/7))k -bufsize $((BR*2))k -tag:v hvc1 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -movflags +faststart "$DST" || { echo "COMPRESS FAILED"; exit 1; }
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of compact "$DST"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$DST")
MID=$(python3 -c "print(max(0, float('$DUR')/2 - 7))")
echo -n "SSIM (15 s from the middle): "
ffmpeg -nostats -ss "$MID" -t 15 -i "$DST" -ss "$MID" -t 15 -i "$SRC" -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep -o "All:[0-9.]*"
for f in "$SRC" "$DST"; do
  echo -n "Loudness $(basename "$f"): "
  ffmpeg -nostats -i "$f" -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep -o "I:.*"
done
echo DONE
