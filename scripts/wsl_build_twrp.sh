#!/usr/bin/env bash
set -euo pipefail

WIN_PROJ="/mnt/c/Users/Phoenix Solutions/.gemini/antigravity/scratch/alcatel-8063-rom"
TWRP_DIR="$HOME/twrp-6.0"

mkdir -p "$TWRP_DIR/device/alcatel/8063" "$WIN_PROJ/out"
rm -rf "$TWRP_DIR/device/alcatel/8063"
cp -r "$WIN_PROJ/device/alcatel/8063" "$TWRP_DIR/device/alcatel/8063"

docker run --rm \
  --user "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  -e USER=builder \
  -v "$TWRP_DIR:/src" \
  android-legacy:16.04 \
  bash -c '
    set -eo pipefail
    cd /src
    source build/envsetup.sh
    lunch omni_8063-eng
    make -j4 recoveryimage
  '

cp "$TWRP_DIR/out/target/product/8063/recovery.img" "$WIN_PROJ/out/twrp_8063_recovery.img"
ls -lh "$WIN_PROJ/out/twrp_8063_recovery.img"
