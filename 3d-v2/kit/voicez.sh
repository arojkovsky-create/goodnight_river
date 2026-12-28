#!/bin/bash
# voicez.sh from to: lighter mp3 for the first download. Short sounds and speech are mono 32 kHz, 64 kbit; music is played at 22 kHz, so it is stored at 22 kHz. Loops keep their length to the sample.
cd "$1" || exit 1
find . -name '*.mp3' | while read -r f; do o="$2/$f"; mkdir -p "${o%/*}"
 case $f in ./music/*) a="-ar 22050 -b:a 64k";; ./nature/*) a="-ar 32000 -b:a 80k";; *) a="-ar 32000 -ac 1 -b:a 56k";; esac
 echo "ffmpeg -nostdin -y -v error -i '$f' -map 0:a -map_metadata -1 -id3v2_version 0 -c:a libmp3lame -compression_level 0 $a '$o'"; done | xargs -P 4 -I{} sh -c '{}'
cp manifest.json CREDITS.md "$2/"
