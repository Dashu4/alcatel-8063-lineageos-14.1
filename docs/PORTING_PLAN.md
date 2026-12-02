# Alcatel OT-8063 (`Pixi4-7_WIFI`) — Research & Build Plan

## 1. Key Research Findings & Partition Fixes
* **Chipset / Display:** MediaTek `MT8127`, ARMv7 Cortex-A7 quad-core, Mali-450 MP4 (Utgard), 600x1024 DSI panel (`lcm=1-KR070IA4T_DSI_VDO`), Android 6.0 (`MRA58K`, kernel `3.18.22+`).
* **Why `ttab` / `8055` TWRP & ROMs fail on `8063`:**
  * `ttab` and `8055` (Android 5.x) map `/system = mmcblk0p6`, `/cache = mmcblk0p7`, `/data = mmcblk0p8`.
  * `OT-8063` (Android 6.0) adds `frp` at `mmcblk0p6`, shifting the layout to:
    * `mmcblk0p5` -> `/custom` (832 MB)
    * `mmcblk0p6` -> `frp` (1 MB)
    * `mmcblk0p7` -> `/system` (2 GB)
    * `mmcblk0p8` -> `/cache` (256 MB)
    * `mmcblk0p9` -> `/data` (~4 GB)
  * Raw boot/recovery/calibration nodes: `/dev/bootimg` (16 MB), `/dev/recovery` (16 MB), `/dev/nvram` (5 MB), `/dev/pro_info` (3 MB), `/dev/uboot` (384 KB), `/dev/logo` (3 MB), `/dev/tee1`, `/dev/tee2`.
* **Reference Trees Downloaded in `trees/`:**
  * `android_device_alcatel_ttab-cm-14.1` (LineageOS 14.1 MT8127 Alcatel reference + MTK bootimg header packer `mkbootimg.mk`)
  * `TWRP_android_device_alcatel_ttab-android-5.1` (TWRP MT8127 Alcatel config)
  * `android_device_alcatel_8055-master` (600x1024 Alcatel MT8127 TWRP config)
  * `device_Mattel_NabiSE-android-6.0` (Android 6.0 MT8127 TWRP `fstab` matching `p7/p8/p9`)

## 2. Stage 1: Safe Backup, Boot Image Inspection & TWRP/Magisk
1. **Enable USB Debugging** on the Alcatel OT-8063 and connect via USB.
2. Run the read-only probe & backup script:
   ```powershell
   .\scripts\01_probe_and_backup.ps1 -PullSystemBlobs
   ```
   *(If `su` is not active on the tablet, use MediaTek `mtkclient` / SP Flash Tool Readback in BROM mode—never `Format All + Download`—to dump `pro_info`, `nvram`, `bootimg`, `recovery`, `uboot`, `seccfg`, `frp`, `custom`.)*
3. Inspect the dumped **16 MB** `bootimg.img` and `recovery.img` to extract the stock `zImage`, `ramdisk`, exact `BOARD_MKBOOTIMG_ARGS`, and `fstab`:
   ```powershell
   python .\scripts\02_inspect_bootimg.py .\backups\<timestamp>\images\bootimg.img -o .\backups\<timestamp>\boot_extracted
   python .\scripts\02_inspect_bootimg.py .\backups\<timestamp>\images\recovery.img -o .\backups\<timestamp>\recovery_extracted
   ```
4. **Test before flashing permanently:**
   * Verify bootloader status (`fastboot getvar all` / `fastboot oem unlock`).
   * Patch the verified **16 MB** `bootimg.img` with Magisk (not `mmcblk0p7`!) and test with `fastboot boot <patched>.img` where supported before `fastboot flash boot`.
   * Generate `device/alcatel/8063` TWRP tree using the extracted stock `zImage`, exact `fstab` (`p7/p8/p9`), and `600x1024` / `portrait_mdpi` settings.

## 3. Stage 2: WSL2 Build Environment & LineageOS 14.1 Port
* **PC Specs:** 423 GB free on `C:\`, 7.82 GB RAM, 8 logical CPUs.
* Create `%UserProfile%\.wslconfig` before building LineageOS 14.1 so Java/Jack does not OOM on 8 GB RAM:
  ```ini
  [wsl2]
  memory=6GB
  swap=24GB
  processors=6
  ```
* Install WSL2 Ubuntu (requires an elevated PowerShell prompt once):
  ```powershell
  wsl --update
  wsl --install -d Ubuntu
  ```
* Inside Ubuntu, build **TWRP first** (fast, ~15–20 GB), test on device, then sync & build **LineageOS 14.1 (`cm-14.1`)** adapting `mt8127/android_device_alcatel_ttab`, `mt8127/android_kernel_alcatel_ttab` (or TCL SourceForge `8063` kernel source), and pulled `8063` `/system` blobs.
