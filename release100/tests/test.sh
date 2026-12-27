set -eu
dir=$(mktemp -d)
# The main-thread dispatcher is not used in the JVM tests.
sed 's/new Handler(Looper.getMainLooper())/null/' Music100.java > "$dir/Music100.java"
cp=/tmp/android.jar:/tmp/kot/kotlinc/lib/kotlin-stdlib.jar
java -jar /tmp/ecj.jar -nowarn -8 -cp "$cp" -d "$dir" Stubs.java HomeRank.java Discover100.java "$dir/Music100.java" tests/Logic.java
java -ea -cp "$dir:$cp" Logic
