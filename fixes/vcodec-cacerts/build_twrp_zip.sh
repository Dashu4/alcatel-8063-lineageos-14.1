#!/usr/bin/env bash
set -euo pipefail
OUT="/mnt/c/Users/Phoenix Solutions/.gemini/antigravity/scratch/alcatel-8063-rom/out"
SRC="$OUT/twrp-fix-zip"
ZIP="$OUT/8063-vcodec-cacerts-fix-twrp.zip"

mkdir -p "$SRC/system/etc/security/cacerts" "$SRC/system/vendor/overlay"
cp -f "$OUT/cacerts/"*.0 "$SRC/system/etc/security/cacerts/"
cp -f "$OUT/SystemUINavbarGrey.apk" "$OUT/SettingsBlackOverlay.apk" "$SRC/system/vendor/overlay/"
sed -i 's/\r$//' \
  "$SRC/META-INF/com/google/android/update-binary" \
  "$SRC/META-INF/com/google/android/updater-script" \
  "$SRC/system/etc/init/vcodec-perms.rc"
chmod 0755 "$SRC/META-INF/com/google/android/update-binary"

python3 - "$SRC" "$ZIP" <<'PY'
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(src):
        for f in sorted(fs):
            full = os.path.join(r, f)
            z.write(full, os.path.relpath(full, src))
print("ZIP_OK:", os.path.getsize(out), "bytes")
with zipfile.ZipFile(out) as z:
    for n in sorted(z.namelist()):
        print(" ", n)
PY
