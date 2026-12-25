# Wireless Android Auto (OpenHU) Setup on Alcatel OT-8063

To run **OpenHU** (`com.andrerinas.headunitrevived`) wirelessly with **LineageOS 14.1** on the Alcatel OT-8063:

## 1. Required Tablet Fixes (Already Included in TWRP Fix Zip `v1.2`)
- **`/dev/Vcodec` permissions:** `/system/etc/init/vcodec-perms.rc` sets `/dev/Vcodec` to `0666 mediacodec:system` and `/dev/MTK_SMI` to `0666` so Android 7.1.2's `mediacodec` (`uid=1046`) can decode H.264 hardware video.
- **Location Services:** Enable **Location** in Android Settings (required on Android 7.1.2 for Wi-Fi Direct / Bluetooth discovery).

## 2. Required OpenHU Settings
In **OpenHU → Settings → Wireless Connection**:
- **Wireless Mode:** `Native` (`wifi-connection-mode=3`)
- **Network Transport:** `Wi-Fi Direct` (`native-ap-transport=0`)
- **Wi-Fi Direct Band / Hotspot Band:** `2.4 GHz` (`wifi-direct-band=1`, `hotspot-band=1`) — the OT-8063 Wi-Fi chip is 2.4 GHz only; 5 GHz fails with `SoftapController: Connection to hostapd Error`.
- **Orientation / Resolution:** Use **Landscape 720p (`1280x720`)** or **Portrait 480p** (`OMX.MTK.VIDEO.DECODER.AVC` has a max height of `1088`, so Portrait `720x1280` is rejected).

## 3. Quick Root Script (Optional)
If OpenHU was previously configured for 5 GHz or Hotspot/Helper mode, run `fixes/openhu/fix_openhu_24g.sh` as root via ADB to apply Wi-Fi Direct + 2.4 GHz directly to `settings.xml`.
