set -eu
mkdir -p qa
pkg=europee.aura.horizon.global
adb install previous92.apk
adb install -r "$pkg.apk"
adb logcat -c
adb shell am start -W "$pkg/app.vitune.android.MainActivity"
sleep 13
adb exec-out screencap -p >qa/home.png
adb logcat -b crash -d |tee qa/crash.log
adb shell pidof "$pkg"
adb shell input tap 65 134
sleep 3
adb exec-out screencap -p >qa/chat.png
adb shell pidof "$pkg"
