#!/usr/bin/env bash
# تجميع لقطات الحلقة في فيلم واحد.
# الاستخدام:
#   bash assemble.sh
# اللقطات لازم تكون في ./clips بأسماء e01_s01.mp4 ... e01_s36.mp4
set -e
cd "$(dirname "$0")"

mkdir -p clips_norm

for f in clips/e01_s*.mp4; do
  name=$(basename "$f")
  echo "→ $name"
  ffmpeg -y -loglevel error -i "$f" \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=24" \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
    -c:a aac -ar 48000 -ac 2 -b:a 192k "clips_norm/$name"
done

python3 build_prompts.py >/dev/null
sed "s|clips/|clips_norm/|g" out/ffmpeg_concat.txt > out/ffmpeg_concat_norm.txt

ffmpeg -y -loglevel error -f concat -safe 0 -i out/ffmpeg_concat_norm.txt \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k \
  episode_001.mp4

echo "تم: episode_001.mp4"
