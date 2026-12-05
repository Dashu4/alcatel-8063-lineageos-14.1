#!/usr/bin/env bash
set -euo pipefail
OUT="/mnt/c/Users/Phoenix Solutions/.gemini/antigravity/scratch/alcatel-8063-rom/out"

docker run --rm -u 1000:1000 \
  -v "$OUT/navbar-overlay":/ov1 \
  -v "$OUT/settings-dark-overlay":/ov2 \
  -v "$OUT":/out \
  -v "$HOME/android-sdk":/sdk \
  android-legacy:16.04 \
  bash -c '
    set -e
    keytool -genkeypair -v -keystore /tmp/ov.jks -storepass android -keypass android -alias ov -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Dashu4,O=CarPower,C=US" >/dev/null 2>&1 || true

    cd /ov1
    /sdk/build-tools/28.0.3/aapt package -f -M AndroidManifest.xml -S res -I /sdk/platforms/android-28/android.jar -F /tmp/u1.apk
    /sdk/build-tools/28.0.3/apksigner sign --ks /tmp/ov.jks --ks-pass pass:android --key-pass pass:android --out /out/SystemUINavbarGrey.apk /tmp/u1.apk

    cd /ov2
    /sdk/build-tools/28.0.3/aapt package -f -M AndroidManifest.xml -S res -I /sdk/platforms/android-28/android.jar -F /tmp/u2.apk
    /sdk/build-tools/28.0.3/apksigner sign --ks /tmp/ov.jks --ks-pass pass:android --key-pass pass:android --out /out/SettingsBlackOverlay.apk /tmp/u2.apk
  '
ls -lh "$OUT/SystemUINavbarGrey.apk" "$OUT/SettingsBlackOverlay.apk"
