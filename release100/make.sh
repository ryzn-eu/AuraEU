set -eu
src=$PWD
cd /tmp
mkdir -p code100 dex100
cp="$PWD/android.jar:$PWD/kot/kotlinc/lib/kotlin-stdlib.jar"
java -jar ecj.jar -nowarn -8 -cp "$cp" -d code100 "$src"/*.java
java -cp r8.jar com.android.tools.r8.D8 --min-api 26 --lib android.jar --classpath kot/kotlinc/lib/kotlin-stdlib.jar --output dex100 code100/HomeRank.class code100/Music100*.class code100/Discover100*.class
python "$src/package.py"
java -jar lib/apksigner_33_0_2.jar sign --key testkey.pk8 --cert testkey.x509.pem --out final100.apk unsigned.apk
java -jar lib/apksigner_33_0_2.jar verify --print-certs final100.apk |head -2
