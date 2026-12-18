#!/usr/bin/env bash
# Build a debug-signed Android APK from the accessible web version.
set -euo pipefail
cd "$(dirname "$0")"
BT="$ANDROID_HOME/build-tools/35.0.0"
JAR="$ANDROID_HOME/platforms/android-35/android.jar"
mkdir -p build/gen build/classes build/dex build/assets/www build/assets/audio
cp -r ../../www/. build/assets/www/
cp -r ../../assets/audio/. build/assets/audio/
"$BT/aapt2" link -I "$JAR" --manifest AndroidManifest.xml --java build/gen \
  -A build/assets --min-sdk-version 26 --target-sdk-version 35 \
  --version-code 11 --version-name 3.3.0 -o build/unsigned.apk
javac -nowarn --release 8 -encoding UTF-8 -classpath "$JAR" \
  -d build/classes $(find src build/gen -name '*.java')
"$BT/d8" --release --min-api 26 --lib "$JAR" --output build/dex \
  $(find build/classes -name '*.class')
(cd build/dex && zip -q ../unsigned.apk classes.dex)
"$BT/zipalign" -f -p 4 build/unsigned.apk build/aligned.apk
if [ ! -f build/debug.keystore ]; then
  keytool -genkeypair -keystore build/debug.keystore -storepass android \
    -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 \
    -validity 10000 -dname "CN=Android Debug,O=Android,C=US" >/dev/null 2>&1
  chmod 600 build/debug.keystore
fi
"$BT/apksigner" sign --ks build/debug.keystore --ks-key-alias androiddebugkey \
  --ks-pass pass:android --key-pass pass:android --out \
  build/GypsyPrincessRescue-debug.apk build/aligned.apk
"$BT/apksigner" verify build/GypsyPrincessRescue-debug.apk
echo "Built build/GypsyPrincessRescue-debug.apk"
