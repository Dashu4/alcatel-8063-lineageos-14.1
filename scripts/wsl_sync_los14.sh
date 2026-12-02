#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/bin:$PATH"

git config --global http.version HTTP/1.1
git config --global http.postBuffer 524288000
git config --global http.lowSpeedLimit 1000
git config --global http.lowSpeedTime 60

cd "$HOME/los-14.1"

# Exclude chromium-webview/prebuilt/* from repo sync (we manage prebuilt/arm directly via git-lfs)
cat > .repo/local_manifests/roomservice.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <remove-project name="LineageOS/android_external_chromium-webview_prebuilt_arm" />
  <remove-project name="LineageOS/android_external_chromium-webview_prebuilt_arm64" />
  <remove-project name="LineageOS/android_external_chromium-webview_prebuilt_x86" />
  <remove-project name="LineageOS/android_external_chromium-webview_prebuilt_x86_64" />
  <project name="mt8127/android_kernel_alcatel_ttab" path="kernel/alcatel/ttab" remote="github" revision="cm-14.1" />
</manifest>
EOF

# Pull actual webview.apk via git-lfs
git -C external/chromium-webview/prebuilt/arm lfs install --local
git -C external/chromium-webview/prebuilt/arm lfs pull
ls -lh external/chromium-webview/prebuilt/arm/webview.apk

# Clean partial worktrees/objects for the 3 repos that hit HTTP/2 reset
rm -rf \
  frameworks/base \
  .repo/projects/frameworks/base.git \
  .repo/project-objects/LineageOS/android_frameworks_base.git \
  packages/inputmethods/LatinIME \
  .repo/projects/packages/inputmethods/LatinIME.git \
  .repo/project-objects/LineageOS/android_packages_inputmethods_LatinIME.git \
  system/extras \
  .repo/projects/system/extras.git \
  .repo/project-objects/LineageOS/android_system_extras.git

repo sync -c -j2 --fail-fast --no-tags --no-clone-bundle </dev/null
echo "LineageOS 14.1 sync complete."
