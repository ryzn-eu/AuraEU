#!/bin/bash
set -euo pipefail
cd "$RUNNER_TEMP/project/AuraIOS"
# Report the failing stage without disclosing private source lines in public logs.
check() {
  local stage=$1
  shift
  echo "Running $stage"
  if ! "$@" >"$RUNNER_TEMP/$stage.log" 2>&1; then
    echo "::error::$stage failed"
    grep -Ei 'error:|failed:|XCTAssert|test case .*failed' "$RUNNER_TEMP/$stage.log" | cut -c1-160 | head -10 || true
    exit 1
  fi
}
if [[ "$1" == tests ]]; then
  check core swift test
  check catalog env AURA_CATALOG=1 swift test --filter CatalogTests.testPublicCatalog
  native=Resolver/Native
  check dsp-build cc -Wall -Wextra -I "$native" "$native/AuraDSP.c" ../qa/effects.c -lm -o validate-effects
  ./validate-effects
  check dependencies bash Resolver/prepare.sh
  check project xcodegen generate
  check simulator bash ../qa/simulator.sh
  grep -q AURA_HLS_OK smoke.log
  check navigation bash ../qa/test-ui.sh
  exit 0
fi
[[ "$1" == device ]]
check device xcodebuild -quiet -project AuraIOS.xcodeproj -scheme AuraIOS -configuration Release -destination 'generic/platform=iOS' -derivedDataPath device-build CURRENT_PROJECT_VERSION=90 CODE_SIGNING_ALLOWED=NO build
app=device-build/Build/Products/Release-iphoneos/AuraIOS.app
plist="$app/Info.plist"
test "$(plutil -extract CFBundleIdentifier raw "$plist")" = europee.aura.horizon.ios
test "$(plutil -extract CFBundleShortVersionString raw "$plist")" = 8.3.5
test "$(plutil -extract CFBundleVersion raw "$plist")" = 90
test -x "$app/AuraIOS"
xcrun lipo "$app/AuraIOS" -verify_arch arm64
test -d "$app/Frameworks/Python.framework"
out="$RUNNER_TEMP/delivery"
mkdir -p Payload "$out"
ditto "$app" Payload/AuraIOS.app
zip -qry "$out/AuraMusic-8.3.5-90-test.ipa" Payload
cd "$out"
unzip -tq AuraMusic-8.3.5-90-test.ipa
shasum -a 256 AuraMusic-8.3.5-90-test.ipa > AuraMusic-8.3.5-90-test.sha256
