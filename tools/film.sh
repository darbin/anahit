#!/bin/sh
# Capture with "npm run film" or "npm run film:social".
# An existing frame directory may be supplied to repeat only the encode.
set -eu
if [ "${ANAHIT_SOCIAL:-0}" = 1 ]; then
  title='social film'
  file=Anahit-Social.mp4
else
  title='exhibition film'
  file=Anahit-Film.mp4
fi
output=${OUTPUT:-$file}
if [ -e "$output" ]; then
  echo "Already exists: $output. Choose a new OUTPUT path." >&2
  exit 1
fi
if [ "$#" -eq 0 ]; then
  scratch=$(mktemp -d "${TMPDIR:-/tmp}/anahit-film.XXXXXX")
  ANAHIT_EXPORT=1 npx playwright test qa/export-film.spec.mjs --grep "$title" --workers=1 --output="$scratch" --reporter=line
  set -- "$scratch"/*-film
fi
frames=$1
test -f "$frames/01139.jpg"
set -- -framerate 30 -start_number 0 -i "$frames/%05d.jpg"
if [ "${ANAHIT_SOCIAL:-0}" = 1 ]; then
  score=$(mktemp "${TMPDIR:-/tmp}/anahit-score.XXXXXX")
  trap 'unlink "$score"' EXIT
  python3 tools/social-score.py "$score"
  set -- "$@" -i "$score" -af volume=-4.5dB -c:a aac -b:a 192k -ar 48000
fi
ffmpeg -nostdin -loglevel error -n "$@" \
  -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p" \
  -c:v libx264 -crf 15 -preset medium -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -metadata title="Anahit Project" -metadata artist="Rem Darbinyan" \
  -metadata comment="Bronze reconstruction with an imagined sitter at Garni" "$output"
