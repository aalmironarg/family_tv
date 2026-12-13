#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
export JAVA_HOME="$PWD/build/jdk"
export PATH="$JAVA_HOME/bin:$PATH"
mkdir -p build/panel resultados/panel
javac --release 8 -cp build/android.jar -d build/panel android/Acceso.java
javac -cp build/apksig.jar -d build/panel android/Firmar.java
java -cp build/r8.jar com.android.tools.r8.D8 --min-api 28 --lib build/android.jar --output build/panel build/panel/ar/familytv/panel/Acceso.class
n=0
for key in netflix disney spotify youtube music retos lecturas; do
    n=$((n+1))
    case "$key" in
        netflix) title=Netflix;; disney) title=Disney+;; spotify) title=Spotify;; youtube) title=YouTube;; music) title='YouTube Music';; retos) title=Retos;; lecturas) title=Lecturas;;
    esac
    dir=build/panel/$key
    mkdir -p "$dir/res/drawable-xhdpi"
    cp "android/res/drawable-xhdpi/ftv_$key.png" "$dir/res/drawable-xhdpi/banner.png"
    cat > "$dir/AndroidManifest.xml" <<MAN
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="ar.familytv.panel.$key" android:versionCode="1" android:versionName="1.0">
  <uses-sdk android:minSdkVersion="28" android:targetSdkVersion="34"/>
  <uses-feature android:name="android.software.leanback" android:required="true"/>
  <uses-feature android:name="android.hardware.touchscreen" android:required="false"/>
  <application android:allowBackup="false" android:label="0$n · $title · Family TV" android:icon="@drawable/banner" android:banner="@drawable/banner" android:theme="@android:style/Theme.NoDisplay">
    <activity android:name="ar.familytv.panel.Acceso" android:exported="true" android:excludeFromRecents="true" android:noHistory="true">
      <intent-filter>
        <action android:name="android.intent.action.MAIN"/>
        <category android:name="android.intent.category.LEANBACK_LAUNCHER"/>
      </intent-filter>
    </activity>
  </application>
</manifest>
MAN
    build/aapt2 compile --dir "$dir/res" -o "$dir/res.zip"
    build/aapt2 link -I build/android.jar --manifest "$dir/AndroidManifest.xml" -o "$dir/base.apk" "$dir/res.zip"
    python3 -c 'import sys,zipfile; z=zipfile.ZipFile(sys.argv[1],"a"); z.write("build/panel/classes.dex","classes.dex",zipfile.ZIP_DEFLATED);z.close()' "$dir/base.apk"
    apk="resultados/panel/$key.apk"
    TV_DEBUG_PASSWORD="$(cat build/.firma)" java -cp build/apksig.jar:build/panel Firmar "$dir/base.apk" "$apk"
    build/aapt2 dump badging "$apk" > "$dir/check.txt"
    grep -F "package: name='ar.familytv.panel.$key'" "$dir/check.txt"
    grep -F 'leanback-launchable-activity' "$dir/check.txt"
    if grep -q 'uses-permission:' "$dir/check.txt"; then exit 1; fi
done
(cd resultados/panel && sha256sum netflix.apk disney.apk spotify.apk youtube.apk music.apk retos.apk lecturas.apk > SHA256SUMS && sha256sum -c SHA256SUMS)
