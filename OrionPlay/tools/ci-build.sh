#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
dest="${1:-build}"
mkdir -p "$dest"
tools/build-game.sh examples/orbit.c "$dest/campo-magnetico.opg"
unzip -p "$dest/campo-magnetico.opg" game > "$dest/game"
chmod 755 "$dest/game"
qemu-ppc64 -L "${QEMU_LD_PREFIX:-/usr/powerpc64-linux-gnu}" "$dest/game" --self-test
python3 -m unittest discover -s tests -p 'test_*.py' -v
sha256sum "$dest/campo-magnetico.opg"
