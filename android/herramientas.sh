#!/usr/bin/env bash
cd "$(dirname "$0")/.." || exit 1
mkdir -p build && cd build || exit 1
set -euo pipefail
get() { curl -fsSL --retry 2 --max-time 240 -o "$2" "$1"; }
google=https://dl.google.com/dl/android/maven2/com/android/tools
get https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse jdk.tar.gz
mkdir -p jdk
tar -xf jdk.tar.gz -C jdk --strip-components=1
jdk/bin/java -version
get https://github.com/JetBrains/kotlin/releases/download/v2.0.21/kotlin-compiler-2.0.21.zip kotlin.zip
unzip -qo kotlin.zip
get "$google/build/aapt2/8.6.1-11315950/aapt2-8.6.1-11315950-linux.jar" aapt2.jar
unzip -qo aapt2.jar aapt2
chmod u+x aapt2
./aapt2 version
get "$google/r8/8.6.27/r8-8.6.27.jar" r8.jar
get "$google/build/apksig/8.6.1/apksig-8.6.1.jar" apksig.jar
get 'https://android.googlesource.com/platform/prebuilts/sdk/+/refs/heads/main/34/public/android.jar?format=TEXT' stubs.txt
base64 -d stubs.txt > android.jar
unzip -tq android.jar
jdk/bin/java -cp r8.jar com.android.tools.r8.D8 --version
JAVA_HOME=$PWD/jdk kotlinc/bin/kotlinc -version
echo LISTO
