set -eu
mkdir -p rank/classes rank/dex
java -jar ecj.jar -nowarn -8 -d rank/classes "$1/HomeRank.java"
java -cp r8.jar com.android.tools.r8.D8 --min-api 26 --output rank/dex rank/classes/HomeRank.class
