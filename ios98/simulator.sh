#!/bin/bash
set -euo pipefail
cd "$RUNNER_TEMP/project/AuraIOS"
udid=$(xcrun simctl list devices available -j | python3 -c 'import json,sys; print(next(d["udid"] for k,devices in sorted(json.load(sys.stdin)["devices"].items(),key=lambda x: ("iOS-18" in x[0],x[0]),reverse=True) if "iOS" in k for d in devices if "iPhone" in d["name"] and "Pro Max" not in d["name"]))')
echo "Preparing iPhone"; xcrun simctl boot "$udid" &
xcodebuild -quiet -project AuraIOS.xcodeproj -scheme AuraIOS -configuration Debug -destination "id=$udid" -derivedDataPath simulator-build ONLY_ACTIVE_ARCH=YES COMPILER_INDEX_STORE_ENABLE=NO SWIFT_COMPILATION_MODE=wholemodule DEBUG_INFORMATION_FORMAT=dwarf build > "$RUNNER_TEMP/sim.log" 2>&1 || { grep -E 'error:' "$RUNNER_TEMP/sim.log" |cut -c1-200|head; exit 1; }
echo "Built simulator"; xcrun simctl bootstatus "$udid" -b
xcrun simctl install "$udid" simulator-build/Build/Products/Debug-iphonesimulator/AuraIOS.app
pkg=europee.aura.horizon.ios
SIMCTL_CHILD_AURA_VERIFY98=1 xcrun simctl launch "$udid" "$pkg"
docs="$(xcrun simctl get_app_container "$udid" "$pkg" data)/Documents"
for page in home assistant settings account library search returned complete; do
  for i in {1..70}; do test ! -f "$docs/$page" || break; sleep 1; done
  test -f "$docs/$page" || { echo "::error::Failed at $page"; exit 1; }
  echo "Simulator reached $page"
  if [[ "$page" == home || "$page" == assistant ]]; then
    xcrun simctl io "$udid" screenshot "$RUNNER_TEMP/$page.png"
    sips -Z 900 "$RUNNER_TEMP/$page.png" --out "$RUNNER_TEMP/preview.png" >/dev/null
    echo "FRAME=$page"
    base64 -i "$RUNNER_TEMP/preview.png" -b 120 | sed 's/^/IOSFRAME=/'
  fi
done
