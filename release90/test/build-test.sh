#!/usr/bin/env bash
set -euo pipefail
export PATH="$ANDROID_HOME/build-tools/35.0.0:$PATH"
jar="$ANDROID_HOME/platforms/android-35/android.jar"
mkdir -p classes dex
cat > AndroidManifest.xml <<'XML'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="it.aura.overlaytest">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="34"/>
  <application android:hasCode="true"/>
  <instrumentation android:name="it.aura.overlaytest.OverlayTest" android:targetPackage="europee.aura.horizon.global"/>
</manifest>
XML
javac --release 11 -classpath "$jar" -d classes OverlayTest.java
jar cf test.jar -C classes .
d8 --lib "$jar" --min-api 26 --output dex test.jar
aapt2 link -I "$jar" --manifest AndroidManifest.xml -o unsigned.apk
zip -j -q -0 unsigned.apk dex/classes.dex
zipalign -f 4 unsigned.apk aligned.apk
bash ../sign.sh aligned.apk overlay-test.apk
