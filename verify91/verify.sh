#!/usr/bin/env bash
set -euo pipefail
export PATH="$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$PATH"
sudo setfacl -m "u:$USER:rw" /dev/kvm
yes | sdkmanager "platform-tools" "emulator" "system-images;android-34;default;x86_64" > setup.log || test -x "$ANDROID_HOME/emulator/emulator"
export ANDROID_AVD_HOME="$RUNNER_TEMP/avd" ANDROID_USER_HOME="$RUNNER_TEMP/avd-home"
mkdir -p "$ANDROID_AVD_HOME" "$ANDROID_USER_HOME"
echo no | avdmanager create avd -n aura91 -k "system-images;android-34;default;x86_64" --device pixel_6 --path "$ANDROID_AVD_HOME/aura91.avd" --force
if ! test -f "$ANDROID_AVD_HOME/aura91.ini"; then
  printf "avd.ini.encoding=UTF-8\npath=%s\ntarget=android-34\n" "$ANDROID_AVD_HOME/aura91.avd" > "$ANDROID_AVD_HOME/aura91.ini"
fi
emulator -avd aura91 -no-window -no-snapshot -no-boot-anim -no-audio -gpu swiftshader_indirect -memory 3072 > emulator.log 2>&1 &
emu=$!
trap 'adb logcat -d -s AuraBeam AndroidRuntime > results.log || true; adb exec-out screencap -p > final.png || true; tail -20 emulator.log; adb emu kill || true' EXIT
for i in {1..120}; do
  kill -0 "$emu"
  if adb shell getprop sys.boot_completed 2>/dev/null | grep -q 1; then break; fi
  sleep 2
done
pkg=europee.aura.horizon.global
launch(){ adb shell am start -W -n "$pkg/app.vitune.android.MainActivity"; sleep 6; }
dump(){
  local attempt
  for attempt in {1..5}; do
    if adb shell uiautomator dump "/sdcard/probe-$attempt.xml" >/dev/null &&
       adb exec-out cat "/sdcard/probe-$attempt.xml" > window.xml &&
       grep -q '</hierarchy>' window.xml; then
      adb shell rm -f "/sdcard/probe-$attempt.xml"
      return 0
    fi
    sleep 2
  done
  return 1
}
tap_label(){ local label="$1"; read -r x y <<< "$(python3 - "$label" <<'PY'
import re,sys,xml.etree.ElementTree as ET
target=sys.argv[1]
node=next(n for n in ET.parse("window.xml").iter("node") if target in (n.get("content-desc"),n.get("text")))
x1,y1,x2,y2=map(int,re.findall(r"\d+",node.get("bounds")))
print((x1+x2)//2,(y1+y2)//2)
PY
)"; adb shell input tap "$x" "$y"; }
dismiss_onboarding(){
  # The app opens its legitimate battery-optimization consent sheet on first use.
  for i in {1..5}; do
    if adb shell dumpsys window | grep "mCurrentFocus" | grep -q "$pkg/"; then return 0; fi
    dump
    if grep -q 'text="CONSENTI"' window.xml; then
      tap_label 'CONSENTI'
      sleep 2
    elif grep -q 'text="Allow"' window.xml; then
      tap_label 'Allow'
      sleep 2
    elif grep -q 'text="Consenti"' window.xml; then
      tap_label 'Consenti'
      sleep 2
    elif grep -q 'text="ALLOW"' window.xml; then
      tap_label 'ALLOW'
      sleep 2
    elif grep -q 'text="Allow app to run in background"' window.xml; then
      adb shell input keyevent 4
      sleep 2
    else
      return 0
    fi
  done
  dump
}
adb shell input keyevent 82
adb install previous.apk
launch
dismiss_onboarding
adb shell am force-stop "$pkg"
adb logcat -c
adb install -r "$pkg.apk"
launch
dismiss_onboarding
adb shell dumpsys package "$pkg" | grep 'versionName=8.4.0'
sleep 12
adb shell pidof "$pkg"
adb logcat -d -s AndroidRuntime chromium AuraArtist | tail -50
dump
cp window.xml home.xml
adb exec-out screencap -p > home.png
python3 - <<'PY'
from xml.etree import ElementTree as ET
print('Home',[(e.get('text') or e.get('content-desc'))[:48] for e in ET.parse("window.xml").iter("node") if e.get('text') or e.get('content-desc')][:42])
PY
grep -q 'Account' window.xml
tap_label Account
sleep 6
dump
adb exec-out screencap -p > account.png
python3 - <<'PY'
from xml.etree import ElementTree as ET
print('Account',[(e.get('text') or e.get('content-desc'))[:48] for e in ET.parse("window.xml").iter("node") if e.get('text') or e.get('content-desc')][:24])
PY
grep -q 'Horizon ID' window.xml
grep -q 'Accedi ad Aura Music' window.xml
adb shell input keyevent 4
sleep 2
adb shell pidof "$pkg"
