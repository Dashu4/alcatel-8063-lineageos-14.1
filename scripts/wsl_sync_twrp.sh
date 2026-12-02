#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/bin:$PATH"

git config --global user.name "Builder"
git config --global user.email "builder@localhost"
git config --global color.ui false

mkdir -p "$HOME/twrp-6.0"
cd "$HOME/twrp-6.0"

if [ ! -d .repo/manifests ]; then
  repo init --depth=1 -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_omni.git -b twrp-6.0 </dev/null
fi

repo sync -c -j4 --no-tags --no-clone-bundle --force-sync </dev/null
echo "TWRP 6.0 sync complete."
