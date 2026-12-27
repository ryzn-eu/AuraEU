#!/bin/bash
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
echo "3f60937aef75b1153e94573860753edff7cd3576a3fd007dfc6ee3ef66a51283  base.apk" | sha256sum -c -
java -jar apktool.jar d -r --only-main-classes base.apk -o unpack
(cd unpack && python3 "$src/patch.py" && python3 "$src/finish.py" && java -Xmx3g -jar ../apktool.jar b -j 3 . -o ../new.apk)
bash "$src/rank.sh" "$src"
python3 "$src/package.py"
apksigner sign --key testkey.pk8 --cert testkey.x509.pem --out AuraMusic-8.4.8-99.apk unsigned.apk
apksigner verify --print-certs AuraMusic-8.4.8-99.apk
