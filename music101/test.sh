set -eu
adb install -g old.apk
adb install -r -g europee.aura.horizon.global.apk
adb shell am start -W -n europee.aura.horizon.global/app.vitune.android.MainActivity
sleep 8
adb shell pidof europee.aura.horizon.global
