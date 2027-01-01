#!/usr/bin/env bash
# Authorized parallel 0.2 laboratory package; build only (no signing).
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?SDK path required}"
: "${JAVA_HOME:?JDK 17 path required}"
: "${ANDROID_NDK:?NDK r28c path required}"
: "${LLAMA_SOURCE:?llama.cpp b13545 source required}"
: "${CMAKE:?CMake 3.31.6 executable required}"
test "$(git -C "$LLAMA_SOURCE" rev-parse HEAD)" = 681ace6c65a042fbd1e29c56ed53346ef83c06df
test ! -e build-apk
export PATH="$JAVA_HOME/bin:$PATH"
bt="$ANDROID_HOME/build-tools/35.0.0"
aj="$ANDROID_HOME/platforms/android-35/android.jar"
strip="$ANDROID_NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip"
readelf="$ANDROID_NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf"
javac -version 2>&1 | grep -q '^javac 17\.'
mkdir -p build-apk/classes build-apk/dex build-apk/stage/lib/arm64-v8a build-apk/assets
cp native/LLAMA-LICENSE.txt build-apk/assets/LLAMA-LICENSE.txt
"$CMAKE" --version | head -1 | grep -Fx 'cmake version 3.31.6'
"$CMAKE" -S native -B build-native -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK/build/cmake/android.toolchain.cmake" -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-30 -DANDROID_STL=c++_static -DCMAKE_BUILD_TYPE=Release -DLLAMA_SOURCE="$LLAMA_SOURCE"
"$CMAKE" --build build-native --target optimus_llama -j4
"$strip" -o build-apk/stage/lib/arm64-v8a/liboptimus_llama.so build-native/liboptimus_llama.so
"$readelf" -h build-apk/stage/lib/arm64-v8a/liboptimus_llama.so | grep -E 'Class:|Machine:'
"$readelf" -d build-apk/stage/lib/arm64-v8a/liboptimus_llama.so | grep NEEDED
"$readelf" -l build-apk/stage/lib/arm64-v8a/liboptimus_llama.so | grep LOAD
"$readelf" -Ws build-apk/stage/lib/arm64-v8a/liboptimus_llama.so | grep 'Java_org_voxterrae_optimus_phone_lab_CommanderActivity_native'
python3 -B - <<'PY'
import xml.etree.ElementTree as ET
ns='http://schemas.android.com/apk/res/android'
ET.register_namespace('android',ns)
m=ET.parse('app/src/main/AndroidManifest.xml')
r=m.getroot();r.set('package','org.voxterrae.optimus.phone.lab2')
app=r.find('application');app.set('{'+ns+'}debuggable','false')
for activity in app.findall('activity'):
 name=activity.attrib['{'+ns+'}name'];activity.set('{'+ns+'}name','org.voxterrae.optimus.phone.lab'+name if name.startswith('.') else name)
m.write('build-apk/AndroidManifest.xml',encoding='utf-8',xml_declaration=True)
PY
"$bt/aapt2" compile --dir app/src/main/res -o build-apk/resources.zip
"$bt/aapt2" link -I "$aj" --manifest build-apk/AndroidManifest.xml --min-sdk-version 30 --target-sdk-version 35 --version-code 9 --version-name 0.2.7-lab -A build-apk/assets -o build-apk/base.apk build-apk/resources.zip
find app/src/main/java -name '*.java' -print > build-apk/java-files.txt
javac --release 17 -classpath "$aj" -g -d build-apk/classes @build-apk/java-files.txt
jar cf build-apk/classes.jar -C build-apk/classes .
"$bt/d8" --debug --min-api 30 --lib "$aj" --output build-apk/dex build-apk/classes.jar
test -s build-apk/dex/classes.dex
cp build-apk/base.apk build-apk/unsigned.apk
cp build-apk/dex/classes.dex build-apk/stage/classes.dex
(cd build-apk/stage && zip -q -9 -r ../unsigned.apk classes.dex lib)
out=build-apk/Optimus-Phone-LAB-0.2.7-UNSIGNED.apk
"$bt/zipalign" -f -P 16 4 build-apk/unsigned.apk "$out"
"$bt/zipalign" -c -P 16 4 "$out"
"$bt/aapt" dump permissions "$out"
"$bt/aapt" dump badging "$out" | head -18
"$bt/aapt" dump xmltree "$out" AndroidManifest.xml
unzip -t "$out" | tail -1
sha256sum "$out"
stat -c '%s bytes' "$out"
