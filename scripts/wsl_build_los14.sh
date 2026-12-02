#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-bacon}"
WIN_PROJ="/mnt/c/Users/Phoenix Solutions/.gemini/antigravity/scratch/alcatel-8063-rom"
LOS_DIR="$HOME/los-14.1"

mkdir -p "$LOS_DIR/device/alcatel" "$LOS_DIR/vendor/alcatel" "$WIN_PROJ/out"
python3 - "$WIN_PROJ" "$LOS_DIR" <<'PYEOF'
import hashlib, os, shutil, sys
win_proj, los_dir = sys.argv[1], sys.argv[2]
pairs = [
    (os.path.join(win_proj, "los14_device/alcatel/8063"), os.path.join(los_dir, "device/alcatel/8063")),
    (os.path.join(win_proj, "vendor/alcatel/8063"), os.path.join(los_dir, "vendor/alcatel/8063")),
]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.digest()
for src, dst in pairs:
    os.makedirs(dst, exist_ok=True)
    keep = set()
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        d_root = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(d_root, exist_ok=True)
        for fn in files:
            s_f = os.path.join(root, fn)
            d_f = os.path.join(d_root, fn)
            keep.add(os.path.normpath(d_f))
            if not os.path.exists(d_f) or os.path.getsize(s_f) != os.path.getsize(d_f) or sha(s_f) != sha(d_f):
                shutil.copy2(s_f, d_f)
    for root, dirs, files in os.walk(dst, topdown=False):
        for fn in files:
            d_f = os.path.normpath(os.path.join(root, fn))
            if d_f not in keep:
                os.remove(d_f)
        if root != dst and not os.listdir(root):
            os.rmdir(root)
PYEOF

# Ensure real arm webview.apk (not removed by repo sync or left as LFS pointer)
WEBVIEW_APK="$LOS_DIR/external/chromium-webview/prebuilt/arm/webview.apk"
if [ ! -f "$WEBVIEW_APK" ] || [ "$(stat -c%s "$WEBVIEW_APK")" -lt 1000000 ]; then
  rm -rf "$LOS_DIR/external/chromium-webview/prebuilt/arm"
  mkdir -p "$LOS_DIR/external/chromium-webview/prebuilt"
  git clone --filter=blob:none https://github.com/LineageOS/android_external_chromium-webview_prebuilt_arm "$LOS_DIR/external/chromium-webview/prebuilt/arm"
  git -C "$LOS_DIR/external/chromium-webview/prebuilt/arm" checkout 6d883cfe7f5f50470b29b21c26aa204205186a1a
  git -C "$LOS_DIR/external/chromium-webview/prebuilt/arm" lfs install --local
  git -C "$LOS_DIR/external/chromium-webview/prebuilt/arm" lfs pull
fi

# Apply MTK frameworks/av patches idempotently
if [ -d "$LOS_DIR/frameworks/av" ]; then
  cd "$LOS_DIR/frameworks/av"
  git am --abort 2>/dev/null || true
  if ! (git log -n 10 --oneline | grep -F "MediaTek: Fix Microphone" >/dev/null); then
    git am --whitespace=nowarn --keep-cr "$LOS_DIR/device/alcatel/8063/patches/frameworks/av/"*
  fi
fi

# Strip xperm rules in system/sepolicy/Android.mk when POLICYVERS=29 (Android 6.0 3.18.22 kernel)
if [ -f "$LOS_DIR/system/sepolicy/Android.mk" ] && ! grep -q "Strip xperm rules when POLICYVERS=29" "$LOS_DIR/system/sepolicy/Android.mk"; then
  python3 - "$LOS_DIR/system/sepolicy/Android.mk" <<'PYEOF'
import sys
p = sys.argv[1]
txt = open(p).read()
marker = '# Strip xperm rules when POLICYVERS=29'
strip_cmd = '\t$(hide) if [ "$(POLICYVERS)" = "29" ]; then perl -0777 -i -pe "s/^(?:allowxperm|dontauditxperm|auditallowxperm|neverallowxperm)\\\\b[^;]*;\\\\s*\\\\n?//mg" $@; fi'
txt = txt.replace("\t$(hide) sed '/dontaudit/d' $@ > $@.dontaudit", f"\t{marker}\n{strip_cmd}\n\t$(hide) sed '/dontaudit/d' $@ > $@.dontaudit")
txt = txt.replace("\t\t-D target_needs_platform_text_relocations=$(TARGET_NEEDS_PLATFORM_TEXT_RELOCATIONS) \\\n\t\t-s $^ > $@\n\n$(LOCAL_BUILT_MODULE): $(sepolicy_policy_recovery.conf)", f"\t\t-D target_needs_platform_text_relocations=$(TARGET_NEEDS_PLATFORM_TEXT_RELOCATIONS) \\\n\t\t-s $^ > $@\n{strip_cmd}\n\n$(LOCAL_BUILT_MODULE): $(sepolicy_policy_recovery.conf)")
txt = txt.replace("built_general_sepolicy.conf := $(LOCAL_BUILT_MODULE)", f"{strip_cmd}\n\nbuilt_general_sepolicy.conf := $(LOCAL_BUILT_MODULE)")
open(p, "w").write(txt)
PYEOF
fi

# Export __xlog_buf_printf from system/core/liblog/logger_write.c for MTK Android 6.0 blobs
if [ -f "$LOS_DIR/system/core/liblog/logger_write.c" ] && ! grep -q "__xlog_buf_printf" "$LOS_DIR/system/core/liblog/logger_write.c"; then
  python3 - "$LOS_DIR/system/core/liblog/logger_write.c" <<'PYEOF'
import sys
p = sys.argv[1]
txt = open(p).read()
txt = txt.replace("#include <errno.h>\n", "#include <errno.h>\n#include <stdarg.h>\n#include <stdio.h>\n", 1)
txt += """
struct xlog_record {
    const char *tag_str;
    const char *fmt_str;
    int prio;
};

LIBLOG_ABI_PUBLIC int __xlog_buf_printf(int bufid, const struct xlog_record *rec, ...)
{
    va_list ap;
    char buf[LOG_BUF_SIZE];

    va_start(ap, rec);
    vsnprintf(buf, LOG_BUF_SIZE, rec->fmt_str, ap);
    va_end(ap);

    return __android_log_buf_write(bufid, rec->prio, rec->tag_str, buf);
}
"""
open(p, "w").write(txt)
PYEOF
fi

docker run --rm \
  --user "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  -e USER=builder \
  -e ANDROID_JACK_VM_ARGS="-Dfile.encoding=UTF-8 -XX:+TieredCompilation -Xmx4g" \
  -e USE_CCACHE=1 \
  -e BUILD_TARGET="$TARGET" \
  -v "$LOS_DIR:/src" \
  android-legacy:16.04 \
  bash -c '
    set -eo pipefail
    cd /src
    export JACK_SERVER_VM_ARGUMENTS="$ANDROID_JACK_VM_ARGS"
    ./prebuilts/sdk/tools/jack-admin install-server prebuilts/sdk/tools/jack-launcher.jar prebuilts/sdk/tools/jack-server-4.8.ALPHA.jar 2>&1 || true
    ./prebuilts/sdk/tools/jack-admin start-server 2>&1 || true
    ./prebuilts/sdk/tools/jack-admin stop-server 2>&1 || true
    if [ -f /tmp/.jack-server/config.properties ]; then
      sed -i "s/^jack.server.max-service=.*/jack.server.max-service=1/" /tmp/.jack-server/config.properties
    fi
    ./prebuilts/sdk/tools/jack-admin start-server 2>&1 || true
    source build/envsetup.sh
    lunch lineage_8063-userdebug
    mka "$BUILD_TARGET" -j2
  '

if [ "$TARGET" = "bootimage" ]; then
  cp "$LOS_DIR/out/target/product/8063/boot.img" "$WIN_PROJ/out/los14_8063_boot.img"
  ls -lh "$WIN_PROJ/out/los14_8063_boot.img"
else
  cp "$LOS_DIR"/out/target/product/8063/lineage-*.zip "$WIN_PROJ/out/"
  ls -lh "$WIN_PROJ/out"/lineage-*.zip
fi
