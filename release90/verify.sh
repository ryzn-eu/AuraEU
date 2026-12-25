#!/usr/bin/env bash
set -euo pipefail
export PATH="$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$PATH"
sudo setfacl -m "u:$USER:rw" /dev/kvm
yes | sdkmanager "platform-tools" "emulator" "system-images;android-34;default;x86_64" > setup.log || test -x "$ANDROID_HOME/emulator/emulator"
export ANDROID_AVD_HOME="$RUNNER_TEMP/avd" ANDROID_USER_HOME="$RUNNER_TEMP/avd-home"
mkdir -p "$ANDROID_AVD_HOME" "$ANDROID_USER_HOME"
echo no | avdmanager create avd -n aura90 -k "system-images;android-34;default;x86_64" --device pixel_6 --path "$ANDROID_AVD_HOME/aura90.avd" --force
if ! test -f "$ANDROID_AVD_HOME/aura90.ini"; then
  printf "avd.ini.encoding=UTF-8\npath=%s\ntarget=android-34\n" "$ANDROID_AVD_HOME/aura90.avd" > "$ANDROID_AVD_HOME/aura90.ini"
fi
emulator -avd aura90 -no-window -no-snapshot -no-boot-anim -no-audio -gpu swiftshader_indirect -memory 3072 > emulator.log 2>&1 &
emu=$!
trap 'adb logcat -d --pid="$(adb shell pidof -s "$pkg" | tr -d "\r")" -s AuraBeam AndroidRuntime > results.log || true; adb exec-out screencap -p > final.png || true; tail -20 emulator.log; adb emu kill || true' EXIT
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
adb shell dumpsys package "$pkg" | grep 'versionName=8.3.5'
for i in {1..6}; do
  dump
  echo "Search Quick card attempt $i"
  if grep -q 'Espandi diretta' window.xml && grep -q 'Ricarica diretta' window.xml; then break; fi
  adb shell input swipe 500 1450 500 700 650
  sleep 2
done
dump
grep -q 'Ricarica diretta' window.xml
grep -q 'Espandi diretta' window.xml
! grep -q 'Apri diretta nel browser' window.xml
adb exec-out screencap -p > quick.png
tap_label 'Espandi diretta'
sleep 3
dump
grep -q 'Riduci diretta' window.xml
adb exec-out screencap -p > fullscreen.png
tap_label 'Riduci diretta'
sleep 3
dump
grep -q 'Ricarica diretta' window.xml
if adb shell pm list features | grep -q 'android.software.picture_in_picture';then
  grep -q 'Picture in Picture' window.xml
  # The system activity must be normal until the explicit PiP button is used.
  ! adb shell dumpsys activity activities | grep -iE 'mode=pinned|windowingMode=pinned' | grep -F "$pkg"
  tap_label 'Picture in Picture'
  sleep 5
  adb shell dumpsys activity activities | grep -iE 'mode=pinned|windowingMode=pinned'
  adb exec-out screencap -p > pip.png
  launch
fi
adb logcat -d --pid="$(adb shell pidof -s "$pkg" | tr -d "\r")" -s AuraBeam AndroidRuntime > results.log
! grep -q 'FATAL EXCEPTION' results.log
adb shell pidof "$pkg"
# The test-only instrumentation uses the installed package and the real player sheet.
adb shell am force-stop "$pkg"
adb install test/overlay-test.apk
adb shell am instrument -w it.aura.overlaytest/.OverlayTest | tee overlay.log
adb pull "/sdcard/Android/data/$pkg/files/." shots || true
for name in mini music restored failed; do
  if test -f "shots/$name.png";then cp "shots/$name.png" .;fi
done
grep -q 'OVERLAY_TEST_OK' overlay.log
adb logcat -d --pid="$(adb shell pidof -s "$pkg" | tr -d "\r")" -s AuraBeam AndroidRuntime > results.log
if grep -q 'FATAL EXCEPTION' results.log;then tail -40 results.log; exit 1;fi
