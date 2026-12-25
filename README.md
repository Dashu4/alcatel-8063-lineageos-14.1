# Alcatel OT-8063 (Pixi4-7_WIFI / MT8127) — TWRP & LineageOS 14.1

Device trees, vendor blobs, shims, and Docker/WSL2 build scripts for **Alcatel OT-8063** (`Pixi4-7_WIFI`, board `topwise/kr070`).

## Screenshots
| Desktop | App Drawer | About Tablet |
| :---: | :---: | :---: |
| ![Desktop](screenshots/desktop.png) | ![App Drawer](screenshots/app_drawer.png) | ![About Tablet](screenshots/about_tablet.png) |

## Hardware Specifications
- **SoC:** MediaTek MT8127 (ARMv7 Cortex-A7, 32-bit)
- **GPU:** ARM Mali-450 MP4
- **Display:** 600 × 1024 (`KR070IA4T_DSI_VDO`)
- **Touchscreen:** Goodix GT910 (flashless, initialized via `/sys/class/misc/tp_cfg/cfg_load_enable`)
- **Stock Base:** Android 6.0 (`MRA58K`), Kernel `3.18.22+`
- **Flash Offsets (`mmcblk0`):**
  - `bootimg`: `0x01d80000` (`16 MB`, `dd bs=4096 seek=7552`)
  - `recovery`: `0x02d80000` (`16 MB`, `dd bs=4096 seek=11648`)
  - `system`: `/dev/block/mmcblk0p7`
  - `cache`: `/dev/block/mmcblk0p8`
  - `data`: `/dev/block/mmcblk0p9`

## Repository Layout
- `device/alcatel/8063/` — TWRP recovery device tree (auto-touch `init.recovery.mt8127.rc` waiting for `/data` mount)
- `los14_device/alcatel/8063/` — LineageOS 14.1 (`cm-14.1`) device tree, `libmtk_symbols`, `wpa_supplicant_8_lib`, `wifi_hal`, `releasetools.py`
- `vendor/alcatel/8063/` — Proprietary vendor blobs (`8063-vendor-blobs.mk` & `libdpframework` `Android.mk`)
- `scripts/` — Boot image inspector (`02_inspect_bootimg.py`), tree prep (`03_prepare_los14_trees.py`), Ubuntu 16.04 `Dockerfile.android-legacy`, and WSL2 build script (`wsl_build_los14.sh`)
- `docs/` — Research & bringup notes

## Status (LineageOS 14.1 / Android 7.1.2)
- **Working:** Display & Mali-450 hardware composition, Touch, Wi-Fi, Audio, Camera (front & back), Bluetooth, Hardware H.264 Video (`vcodec-perms.rc`), Wireless Android Auto (OpenHU — see [docs/OPENHU_WIRELESS_SETUP.md](docs/OPENHU_WIRELESS_SETUP.md))
- **Hardware Notes:**
  - `Pixi4-7_WIFI` has no GPS hardware.
 
## Key MT8127 + Android 6.0 Kernel Compatibility Fixes
- `POLICYVERS := 29` (strips Nougat `xperm` rules so the Android 6.0 `3.18.22+` kernel loads `/sepolicy` cleanly)
- `init.aee.rc` disables stock `LD_PRELOAD libdirect-coredump.so`
- `liblog.so` exports `__xlog_buf_printf` for MT8127 Android 6.0 blobs
- `LINKER_FORCED_SHIM_LIBS` shims `libGLES_mali.so`, `audio.primary.mt8127.so`, `camera.mt8127.so`, `libmtkjpeg.so` (`__pthread_gettid`), `libMtkOmxVenc.so`, `libMtkOmxVdecEx.so`, `libcam_utils.so`, `libwvm.so`, and `thermal`
- Safe `releasetools.py` flashes `boot.img` to `mmcblk0` offset `seek=7552` via `/tmp/boot_target.img`
