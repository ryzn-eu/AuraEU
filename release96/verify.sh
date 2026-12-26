python3 release96/verify.py
a=$?
adb shell am force-stop europee.aura.horizon.global
python3 release96/verify-live.py
b=$?
adb logcat -b crash -d |tail -40
exit $((a||b))
