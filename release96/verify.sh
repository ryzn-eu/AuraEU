set -eu
adb install -g previous92.apk
adb install -r -g europee.aura.horizon.global.apk
adb shell dumpsys deviceidle whitelist +europee.aura.horizon.global
python3 release96/verify-live.py
