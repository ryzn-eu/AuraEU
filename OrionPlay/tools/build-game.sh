#!/bin/sh
# Usage: tools/build-game.sh source.c output.opg [data]
set -eu
d=$(mktemp -d)
trap 'rm -f "$d/game"; rmdir "$d"' EXIT
compiler=${CC:-powerpc64-linux-gnu-gcc}
"$compiler" -std=gnu11 -Wall -O2 -mcpu=powerpc64 -mabi=elfv1 -mno-altivec -mno-vsx -fno-pie -no-pie -Wl,--build-id=none -s "$1" -o "$d/game" -ldl
if [ "$#" -gt 2 ]; then
 python3 "$(dirname "$0")/pack.py" "$d/game" "$2" --data "$3"
else
 python3 "$(dirname "$0")/pack.py" "$d/game" "$2"
fi
