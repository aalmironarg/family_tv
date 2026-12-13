#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
export JAVA_HOME="$PWD/build/jdk"
export PATH="$JAVA_HOME/bin:$PATH"
PYTHONPATH=. python3 -B android/banco.py
bash backend/certificado.sh
echo "$TV_HOST" >build/assets/host.txt
mkdir -p build/redres/raw
cp resultados/red/servidor.crt build/redres/raw/familytv.crt
build/aapt2 compile --dir build/redres -o build/redres.zip
build/aapt2 compile --dir android/res -o build/res.zip
build/aapt2 link -I build/android.jar --manifest android/AndroidManifest.xml -o build/entrada.apk -A build/assets build/res.zip build/redres.zip
build/kotlinc/bin/kotlinc android/src/*.kt -jvm-target 1.8 -classpath build/android.jar -d build/app.jar
java -Xmx1200m -cp build/r8.jar com.android.tools.r8.D8 --min-api 28 --lib build/android.jar --output build/dex.zip build/app.jar build/kotlinc/lib/kotlin-stdlib.jar
python3 - <<'PY'
import zipfile
with zipfile.ZipFile('build/dex.zip') as d, zipfile.ZipFile('build/entrada.apk','a') as a:
    for n in d.namelist():
        if n.endswith('.dex'):
            a.writestr(n,d.read(n),zipfile.ZIP_DEFLATED)
PY
if [[ ! -f build/piloto.p12 ]]; then
    python3 -c 'import secrets;print(secrets.token_hex(32))' > build/.firma
    keytool -genkeypair -alias piloto -keystore build/piloto.p12 -storetype pkcs12 -storepass:file build/.firma -keyalg RSA -keysize 3072 -validity 3650 -dname 'CN=Family TV Local Debug'
fi
TV_DEBUG_PASSWORD="$(cat build/.firma)" java -cp build/apksig.jar android/Firmar.java
build/aapt2 dump badging build/FamilyTV.apk | grep -E 'package:|sdkVersion|targetSdk|leanback-launchable|uses-permission'
sha256sum build/FamilyTV.apk
