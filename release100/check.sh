set -eu
adb install -g previous92.apk
adb install -r -g europee.aura.horizon.global.apk
adb logcat -c
python3 release100/check.py
