#!/usr/bin/env python3
"""Prepare vendor/alcatel/8063 and los14_device/alcatel/8063 from OT-8063 dumps + ttab cm-14.1 reference."""
import os
import shutil
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYS_PULL = os.path.join(ROOT, "backups", "20261201_100857", "system_pull")
BOOT_RAMDISK = os.path.join(ROOT, "backups", "20261201_100857", "boot_extracted", "ramdisk")
ZIMAGE = os.path.join(ROOT, "backups", "20261201_100857", "boot_extracted", "zImage")
TTAB = os.path.join(ROOT, "trees", "android_device_alcatel_ttab-cm-14.1")

VENDOR_OUT = os.path.join(ROOT, "vendor", "alcatel", "8063")
DEVICE_OUT = os.path.join(ROOT, "los14_device", "alcatel", "8063")

# Standard AOSP/LineageOS shared libraries built from source in cm-14.1 (do NOT overwrite with M blobs)
AOSP_LIBS = {
    "libc.so", "libm.so", "libdl.so", "libstdc++.so", "libc++.so", "liblog.so",
    "libcutils.so", "libutils.so", "libbinder.so", "libui.so", "libgui.so",
    "libsync.so", "libhardware.so", "libhardware_legacy.so", "libmedia.so",
    "libstagefright.so", "libstagefright_foundation.so", "libstagefright_omx.so",
    "libstagefright_yuv.so", "libstagefright_enc_common.so", "libstagefright_avc_common.so",
    "libcamera_client.so", "libcamera_metadata.so", "libnativehelper.so",
    "libEGL.so", "libGLESv1_CM.so", "libGLESv2.so", "libGLESv3.so", "libETC1.so",
    "libcrypto.so", "libssl.so", "libz.so", "libexpat.so", "libsqlite.so",
    "libselinux.so", "libion.so", "libaudioutils.so", "libtinyalsa.so",
    "libtinycompress.so", "libtinyxml.so", "libpowermanager.so", "libnbaio.so",
    "libsonivox.so", "libvorbisidec.so", "libeffects.so", "libskia.so",
    "libjpeg.so", "libpng.so", "libicuuc.so", "libicui18n.so", "libandroid_runtime.so",
    "libandroidfw.so", "libnetutils.so", "libusbhost.so", "libwpa_client.so",
    "libunwind.so", "libbacktrace.so", "libmemunreachable.so", "libbase.so",
    "libprocessgroup.so", "libpackagelistparser.so", "libpcre.so", "liblzma.so",
    "libgccdemangle.so", "libdrmframework.so", "libdrmframework_jni.so",
    "libprotobuf-cpp-lite.so", "libprotobuf-cpp-full.so", "libRScpp.so", "libRS.so",
    "libbcinfo.so", "libblas.so", "libft2.so", "libharfbuzz_ng.so",
    "libmediautils.so", "libaudiopolicymanager.so", "libaudioflinger.so",
    "libcameraservice.so", "libjpeg.so", "libopus.so", "libspeexresampler.so",
    "libwebrtc_audio_preprocessing.so", "libmediandk.so", "libvulkan.so",
    "libkeystore_binder.so", "libkeymaster_messages.so", "libsoftkeymasterdevice.so",
    "libminui.so", "libext4_utils.so", "libsparse.so", "libf2fs_sparseblock.so",
    "libdiskconfig.so", "libsuspend.so", "libnl.so", "libiprouteutil.so",
    "libnetlink.so", "libcurl.so", "libstlport.so", "libxlog.so", "libmtk_symbols.so",
}

SEED_FILES = [
    # Binaries
    "bin/6620_launcher",
    "bin/6620_wmt_concurrency",
    "bin/6620_wmt_lpbk",
    "bin/MtkCodecService",
    "bin/aal",
    "bin/akmd09911",
    "bin/akmd8963",
    "bin/audiocmdservice_atci",
    "bin/guiext-server",
    "bin/kisd",
    "bin/mcDriverDaemon",
    "bin/msensord",
    "bin/nvram_agent_binder",
    "bin/nvram_daemon",
    "bin/pq",
    "bin/thermal",
    "bin/thermal_manager",
    "bin/thermald",
    "bin/wmt_loader",
    # Firmware & configs
    "etc/custom.conf",
    "etc/firmware/ROMv2_patch_1_0_hdr.bin",
    "etc/firmware/ROMv2_patch_1_1_hdr.bin",
    "etc/firmware/WIFI_RAM_CODE_8127",
    "etc/firmware/WMT_SOC.cfg",
    "etc/mtk_omx_core.cfg",
    # EGL & HALs
    "lib/egl/egl.cfg",
    "lib/egl/libGLES_mali.so",
    "lib/hw/audio.primary.mt8127.so",
    "lib/hw/camera.mt8127.so",
    "lib/hw/gatekeeper.mt8127.so",
    "lib/hw/gralloc.mt8127.so",
    "lib/hw/hwcomposer.mt8127.so",
    "lib/hw/keystore.mt8127.so",
    "lib/hw/sensors.mt8127.so",
    # MTK OMX / Video / Camera / NVRAM / TEE / Audio core blobs
    "lib/libMtkOmxCore.so",
    "lib/libMtkOmxVdecEx.so",
    "lib/libMtkOmxVenc.so",
    "lib/libMtkOmxAdpcmDec.so",
    "lib/libMtkOmxAdpcmEnc.so",
    "lib/libMtkOmxAlacDec.so",
    "lib/libMtkOmxApeDec.so",
    "lib/libMtkOmxFlacDec.so",
    "lib/libMtkOmxG711Dec.so",
    "lib/libMtkOmxGsmDec.so",
    "lib/libMtkOmxMp3Dec.so",
    "lib/libMtkOmxRawDec.so",
    "lib/libMtkOmxVorbisEnc.so",
    "lib/libvp8dec_sa.ca7.so",
    "lib/libvp9dec_sa.ca7.so",
    "lib/libmp4enc_sa.ca7.so",
    "lib/libstagefrighthw.so",
    "lib/libdpframework.so",
    "lib/libgpu_aux.so",
    "lib/libgem.so",
    "lib/libmtk_mali_user.so",
    "lib/libgralloc_extra.so",
    "lib/libmtk_drvb.so",
    "lib/libion_mtk.so",
    "lib/libm4u.so",
    "lib/libbwc.so",
    "lib/libtz_uree.so",
    "lib/lib_uree_mtk_crypto.so",
    "lib/libnvram.so",
    "lib/libnvram_daemon_callback.so",
    "lib/libnvram_platform.so",
    "lib/libnvram_sec.so",
    "lib/libnvramagentclient.so",
    "lib/libcustom_nvram.so",
    "lib/libfile_op.so",
    "lib/libhwm.so",
    "lib/libaed.so",
    "lib/libperfservicenative.so",
    "lib/libshowlogo.so",
    "lib/libmmprofile.so",
    "lib/lib3a.so",
    "lib/libcam.camadapter.so",
    "lib/libcam.campipe.so",
    "lib/libcam.camshot.so",
    "lib/libcam.client.so",
    "lib/libcam.device1.so",
    "lib/libcam.exif.so",
    "lib/libcam.paramsmgr.so",
    "lib/libcam.utils.sensorlistener.so",
    "lib/libcam.utils.so",
    "lib/libcam_hwutils.so",
    "lib/libcam_mmp.so",
    "lib/libcam_platform.so",
    "lib/libcam_utils.so",
    "lib/libcamalgo.so",
    "lib/libcamdrv.so",
    "lib/libcameracustom.so",
    "lib/libfeatureio.so",
    "lib/libimageio.so",
    "lib/libimageio_plat_drv.so",
    "lib/libmhalImageCodec.so",
    "lib/libmtkjpeg.so",
    "lib/libmtk_mmutils.so",
    "lib/libJpgDecPipe.so",
    "lib/libJpgEncPipe.so",
    "lib/libGdmaScalerPipe.so",
    "lib/libSwJpgCodec.so",
    "lib/libBnMtkCodec.so",
    "lib/liburee_meta_drmkeyinstall_v2.so",
    "lib/libdrmmtkutil.so",
    "lib/libdrmmtkwhitelist.so",
    # Vendor blobs
    "vendor/lib/libwvdrm_L3.so",
    "vendor/lib/libWVStreamControlAPI_L3.so",
    "vendor/lib/libwvm.so",
    "vendor/lib/libdrmwvmplugin.so",
    "vendor/lib/mediadrm/libwvdrmengine.so",
    "vendor/media/LMspeed_508.emd",
    "vendor/media/PFFprec_600.emd",
]


def resolve_src(rel: str) -> str | None:
    parts = rel.split("/")
    top = parts[0]
    sub = os.path.join(*parts[1:])
    for cand in (
        os.path.join(SYS_PULL, top, top, sub),
        os.path.join(SYS_PULL, top, sub),
        os.path.join(SYS_PULL, rel),
    ):
        if os.path.isfile(cand):
            return cand
    return None


def elf_needed(path: str) -> list[str]:
    with open(path, "rb") as f:
        b = f.read()
    if b[:4] != b"\x7fELF" or b[4] != 1:
        return []
    e_shoff = struct.unpack_from("<I", b, 32)[0]
    e_shentsize, e_shnum, _ = struct.unpack_from("<HHH", b, 46)
    secs = [struct.unpack_from("<10I", b, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    dyn = [s for s in secs if s[1] == 6]
    if not dyn:
        return []
    dyn = dyn[0]
    strtab = secs[dyn[6]]
    strs = b[strtab[4] : strtab[4] + strtab[5]]
    out = []
    for off in range(dyn[4], dyn[4] + dyn[5], 8):
        tag, val = struct.unpack_from("<Ii", b, off)
        if tag == 1:
            end = strs.find(b"\x00", val)
            if end != -1:
                out.append(strs[val:end].decode("ascii", "replace"))
    return out


def build_vendor_tree() -> None:
    if os.path.exists(VENDOR_OUT):
        shutil.rmtree(VENDOR_OUT)
    prop_dir = os.path.join(VENDOR_OUT, "proprietary")
    os.makedirs(prop_dir, exist_ok=True)

    # Map every .so available in system_pull/lib and system_pull/vendor/lib
    avail_libs: dict[str, tuple[str, str]] = {}
    for prefix, base in [
        ("lib", os.path.join(SYS_PULL, "lib", "lib")),
        ("vendor/lib", os.path.join(SYS_PULL, "vendor", "vendor", "lib")),
    ]:
        for r, _, fs in os.walk(base):
            for fn in fs:
                if fn.endswith(".so"):
                    rel_sub = os.path.relpath(os.path.join(r, fn), base).replace("\\", "/")
                    avail_libs.setdefault(fn, (f"{prefix}/{rel_sub}", os.path.join(r, fn)))

    selected: dict[str, str] = {}
    queue: list[str] = []
    missing_seeds: list[str] = []

    for rel in SEED_FILES:
        src = resolve_src(rel)
        if src:
            selected[rel] = src
            queue.append(rel)
        else:
            missing_seeds.append(rel)

    unresolved_needed: set[str] = set()
    visited: set[str] = set()
    while queue:
        cur = queue.pop(0)
        if cur in visited:
            continue
        visited.add(cur)
        for dep in elf_needed(selected[cur]):
            if dep in AOSP_LIBS:
                continue
            if dep in avail_libs:
                dep_rel, dep_src = avail_libs[dep]
                if dep_rel not in selected:
                    selected[dep_rel] = dep_src
                    queue.append(dep_rel)
            else:
                unresolved_needed.add(f"{dep} (from {cur})")

    for rel, src in sorted(selected.items()):
        dst = os.path.join(prop_dir, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

    lines = [
        "# Auto-generated proprietary blobs for Alcatel OT-8063 (Pixi4-7_WIFI / MT8127)",
        "PRODUCT_COPY_FILES += \\",
    ]
    sorted_rels = sorted(selected.keys())
    for idx, rel in enumerate(sorted_rels):
        sep = " \\" if idx < len(sorted_rels) - 1 else ""
        lines.append(f"    vendor/alcatel/8063/proprietary/{rel}:system/{rel}{sep}")

    with open(os.path.join(VENDOR_OUT, "8063-vendor-blobs.mk"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    with open(os.path.join(VENDOR_OUT, "8063-vendor.mk"), "w", newline="\n") as f:
        f.write(
            "$(call inherit-product, vendor/alcatel/8063/8063-vendor-blobs.mk)\n"
        )

    with open(os.path.join(VENDOR_OUT, "BoardConfigVendor.mk"), "w", newline="\n") as f:
        f.write("# Generated for Alcatel OT-8063\n")

    print(f"Vendor tree generated: {len(selected)} blobs copied.")
    if missing_seeds:
        print("Missing optional seeds:", missing_seeds)
    if unresolved_needed:
        print("Unresolved non-AOSP NEEDED:", sorted(unresolved_needed))


def build_device_tree() -> None:
    if os.path.exists(DEVICE_OUT):
        shutil.rmtree(DEVICE_OUT)
    os.makedirs(DEVICE_OUT, exist_ok=True)

    # Copy shared subdirs from ttab cm-14.1
    for sub in (
        "bluetooth",
        "configs",
        "include",
        "libbt-vendor-mtk",
        "liblights",
        "libmtk_symbols",
        "overlay",
        "patches",
        "seccomp",
        "sepolicy",
        "wifi_hal",
    ):
        src = os.path.join(TTAB, sub)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(DEVICE_OUT, sub))

    # Replace configs with actual stock OT-8063 configs where present
    config_map = {
        "etc/audio_policy.conf": "configs/audio_policy.conf",
        "etc/audio_device.xml": "configs/audio_device.xml",
        "etc/audio_effects.conf": "configs/audio_effects.conf",
        "etc/media_codecs.xml": "configs/media/media_codecs.xml",
        "etc/media_codecs_mediatek_video.xml": "configs/media/media_codecs_mediatek_video.xml",
        "etc/media_codecs_mediatek_audio.xml": "configs/media/media_codecs_mediatek_audio.xml",
        "etc/media_codecs_performance.xml": "configs/media/media_codecs_performance.xml",
        "etc/bluetooth/btconfig.xml": "configs/bluetooth/btconfig.xml",
        "etc/bluetooth/bt_did.conf": "configs/bluetooth/bt_did.conf",
        "etc/wifi/wpa_supplicant.conf": "configs/wifi/wpa_supplicant.conf",
        "etc/wifi/wpa_supplicant_overlay.conf": "configs/wifi/wpa_supplicant_overlay.conf",
        "etc/wifi/p2p_supplicant_overlay.conf": "configs/wifi/p2p_supplicant_overlay.conf",
    }
    for s_rel, d_rel in config_map.items():
        s = resolve_src(s_rel)
        if s:
            d = os.path.join(DEVICE_OUT, d_rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)

    # Prebuilt stock 3.18.22+ zImage
    os.makedirs(os.path.join(DEVICE_OUT, "prebuilt"), exist_ok=True)
    shutil.copy2(ZIMAGE, os.path.join(DEVICE_OUT, "prebuilt", "zImage"))

    # Copy mkbootimg.mk from our verified TWRP device tree
    shutil.copy2(
        os.path.join(ROOT, "device", "alcatel", "8063", "mkbootimg.mk"),
        os.path.join(DEVICE_OUT, "mkbootimg.mk"),
    )

    # Android.mk
    with open(os.path.join(DEVICE_OUT, "Android.mk"), "w", newline="\n") as f:
        f.write(
            "LOCAL_PATH := $(call my-dir)\n\n"
            "ifeq ($(TARGET_DEVICE),8063)\n"
            "include $(call all-makefiles-under,$(LOCAL_PATH))\n"
            "endif\n"
        )

    # AndroidBoard.mk
    with open(os.path.join(DEVICE_OUT, "AndroidBoard.mk"), "w", newline="\n") as f:
        f.write(
            "LOCAL_PATH := $(call my-dir)\n"
            "include $(CLEAR_VARS)\n"
            "ALL_PREBUILT += $(INSTALLED_KERNEL_TARGET)\n"
            "-include vendor/alcatel/8063/AndroidBoardVendor.mk\n"
        )

    # AndroidProducts.mk & vendorsetup.sh
    with open(os.path.join(DEVICE_OUT, "AndroidProducts.mk"), "w", newline="\n") as f:
        f.write("PRODUCT_MAKEFILES := \\\n    $(LOCAL_DIR)/lineage.mk\n")

    with open(os.path.join(DEVICE_OUT, "vendorsetup.sh"), "w", newline="\n") as f:
        f.write("add_lunch_combo lineage_8063-userdebug\n")

    # init/libinit_8063.cpp
    os.makedirs(os.path.join(DEVICE_OUT, "init"), exist_ok=True)
    with open(os.path.join(DEVICE_OUT, "init", "Android.mk"), "w", newline="\n") as f:
        f.write(
            "LOCAL_PATH := $(call my-dir)\n"
            "include $(CLEAR_VARS)\n"
            "LOCAL_MODULE_TAGS := optional\n"
            "LOCAL_C_INCLUDES := system/core/init\n"
            "LOCAL_CFLAGS := -Wall\n"
            "LOCAL_SRC_FILES := init_8063.cpp\n"
            "LOCAL_MODULE := libinit_8063\n"
            "include $(BUILD_STATIC_LIBRARY)\n"
        )
    with open(os.path.join(DEVICE_OUT, "init", "init_8063.cpp"), "w", newline="\n") as f:
        f.write(
            '#include <stdlib.h>\n'
            '#include "vendor_init.h"\n'
            '#include "property_service.h"\n'
            '#include "log.h"\n'
            '#include "util.h"\n'
            '#define _REALLY_INCLUDE_SYS__SYSTEM_PROPERTIES_H_\n'
            '#include <sys/_system_properties.h>\n\n'
            'void property_override(char const prop[], char const value[]) {\n'
            '    prop_info *pi = (prop_info*) __system_property_find(prop);\n'
            '    if (pi) __system_property_update(pi, value, strlen(value));\n'
            '    else __system_property_add(prop, strlen(prop), value, strlen(value));\n'
            '}\n\n'
            'void vendor_load_properties() {\n'
            '    property_override("ro.product.model", "8063");\n'
            '    property_override("ro.product.device", "Pixi4-7_WIFI");\n'
            '    property_override("ro.product.brand", "TCL");\n'
            '    property_override("ro.product.manufacturer", "alcatel");\n'
            '}\n'
        )

    # Ramdisk for LineageOS 14.1 (adapted from stock 8063 + ttab cm-14.1)
    ramdisk_out = os.path.join(DEVICE_OUT, "ramdisk")
    os.makedirs(ramdisk_out, exist_ok=True)

    # fstab.mt8127 (exact mmcblk0p7/p8/p9/p5 + 11240000.mmc*)
    fstab_content = (
        "# Android fstab file for Alcatel OT-8063 (MT8127)\n"
        "/dev/block/mmcblk0p7    /system     ext4    ro                                                      wait\n"
        "/dev/block/mmcblk0p9    /data       ext4    noatime,nosuid,nodev,noauto_da_alloc,discard            wait,check,resize,encryptable=footer\n"
        "/dev/block/mmcblk0p8    /cache      ext4    noatime,nosuid,nodev,noauto_da_alloc,discard            wait,check\n"
        "/dev/block/mmcblk0p5    /custom     ext4    ro                                                      wait\n"
        "/devices/soc/11240000.mmc*  auto    vfat    defaults                                                voldmanaged=sdcard1:auto,encryptable=userdata\n"
        "/devices/platform/mt_usb*   auto    vfat    defaults                                                voldmanaged=usbotg:auto\n"
    )
    with open(os.path.join(ramdisk_out, "fstab.mt8127"), "w", newline="\n") as f:
        f.write(fstab_content)

    # recovery.fstab (matching TWRP / Lineage recovery)
    shutil.copy2(
        os.path.join(ROOT, "device", "alcatel", "8063", "recovery", "etc", "twrp.fstab"),
        os.path.join(DEVICE_OUT, "recovery.fstab"),
    )

    # Copy stock 8063 init.mt8127usb.rc, ueventd.mt8127.rc, init.aee.rc, init.common_svc.rc, enableswap.sh
    for fname in ("init.mt8127usb.rc", "ueventd.mt8127.rc", "init.aee.rc", "init.common_svc.rc", "enableswap.sh"):
        src_f = os.path.join(BOOT_RAMDISK, fname)
        if os.path.isfile(src_f):
            shutil.copy2(src_f, os.path.join(ramdisk_out, fname))

    # Adapt init.project.rc (remove non-existent insmod mtk_wmt_detect.ko or keep harmless, add /data/goodix)
    with open(os.path.join(BOOT_RAMDISK, "init.project.rc"), "r", encoding="utf-8", errors="replace") as f:
        proj_rc = f.read()
    with open(os.path.join(ramdisk_out, "init.project.rc"), "w", newline="\n") as f:
        f.write(proj_rc)

    # init.charging.rc with mmcblk0p7!
    with open(os.path.join(ramdisk_out, "init.charging.rc"), "w", newline="\n") as f:
        f.write(
            "# LPM\n"
            "on property:ro.bootmode=charger\n"
            "    mount ext4 /dev/block/mmcblk0p7 /system wait ro\n\n"
            "service charger /charger\n"
            "    class charger\n"
            "    critical\n"
            "    seclabel u:r:healthd:s0\n\n"
            "on charger\n"
            "    write /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor powersave\n"
        )

    # Adapt init.mt8127.rc from stock 8063: import init.charging.rc, init.mt8127usb.rc, mount_all /fstab.mt8127,
    # remove /emmc@* direct refs in favor of /dev/block/mmcblk0p*, keep tp_cfg/cfg_load_enable
    with open(os.path.join(BOOT_RAMDISK, "init.mt8127.rc"), "r", encoding="utf-8", errors="replace") as f:
        rc = f.read()
    rc = rc.replace("#import init.mt8127usb.rc", "import init.mt8127usb.rc\nimport init.charging.rc")
    rc = rc.replace("import init.connectivity.rc", "#import init.connectivity.rc")
    rc = rc.replace("/emmc@usrdata", "/dev/block/mmcblk0p9")
    rc = rc.replace("/emmc@android", "/dev/block/mmcblk0p7")
    rc = rc.replace("/emmc@frp", "/dev/block/mmcblk0p6")
    rc = rc.replace("chomd 0644 /system/lib/zterilPara", "#chomd 0644 /system/lib/zterilPara")
    with open(os.path.join(ramdisk_out, "init.mt8127.rc"), "w", newline="\n") as f:
        f.write(rc)

    # system.prop
    with open(os.path.join(DEVICE_OUT, "system.prop"), "w", newline="\n") as f:
        f.write(
            "# System properties for Alcatel OT-8063 (Pixi4-7_WIFI / MT8127)\n"
            "ro.sf.lcd_density=160\n"
            "ro.sf.hwrotation=0\n"
            "debug.hwui.render_dirty_regions=false\n"
            "ro.opengles.version=131072\n"
            "ro.audio.silent=0\n"
            "wifi.interface=wlan0\n"
            "ro.mediatek.wlan.wsc=1\n"
            "ro.mediatek.wlan.p2p=1\n"
            "mediatek.wlan.ctia=0\n"
            "wifi.tethering.interface=ap0\n"
            "wifi.direct.interface=p2p0\n"
            "ro.sys.usb.storage.type=mtp,mass_storage\n"
            "ro.sys.usb.charging.only=yes\n"
            "drm.service.enabled=true\n"
            "ro.mtk_in_house_tee_support=true\n"
            "mtk_in_house_tee_support=true\n"
            "persist.radio.combo.chipid=-1\n"
            "mediatek.wlan.chip=mediatek.wlan.module.postfix=_\n"
            "ro.egl.destroy_after_detach=true\n"
            "ro.frp.pst=/dev/block/mmcblk0p6\n"
            "persist.sys.strictmode.visual=0\n"
            "persist.sys.strictmode.disable=1\n"
            "ro.enable_boot_charger_mode=1\n"
            "ro.radio.noril=1\n"
            "ro.carrier=wifi-only\n"
            "dalvik.vm.heapstartsize=5m\n"
            "dalvik.vm.heapgrowthlimit=128m\n"
            "dalvik.vm.heapsize=256m\n"
            "dalvik.vm.heaptargetutilization=0.75\n"
            "dalvik.vm.heapminfree=512k\n"
            "dalvik.vm.heapmaxfree=2m\n"
        )

    # BoardConfig.mk for LineageOS 14.1
    with open(os.path.join(DEVICE_OUT, "BoardConfig.mk"), "w", newline="\n") as f:
        f.write(
            "USE_CAMERA_STUB := false\n\n"
            "DEVICE_DIR := device/alcatel/8063\n"
            "VENDOR_DIR := vendor/alcatel/8063\n\n"
            "TARGET_SPECIFIC_HEADER_PATH := $(DEVICE_DIR)/include\n"
            "-include $(VENDOR_DIR)/BoardConfigVendor.mk\n\n"
            "# Platform\n"
            "TARGET_BOARD_PLATFORM := mt8127\n"
            "TARGET_BOARD_PLATFORM_GPU := mali-450mp4\n\n"
            "# Arch\n"
            "TARGET_ARCH := arm\n"
            "TARGET_ARCH_VARIANT := armv7-a-neon\n"
            "TARGET_CPU_VARIANT := cortex-a7\n"
            "TARGET_CPU_ABI := armeabi-v7a\n"
            "TARGET_CPU_ABI2 := armeabi\n"
            "TARGET_CPU_SMP := true\n"
            "ARCH_ARM_HAVE_TLS_REGISTER := true\n"
            "ARCH_ARM_HAVE_NEON := true\n\n"
            "TARGET_NO_BOOTLOADER := true\n"
            "BOARD_HAS_NO_SELECT_BUTTON := true\n"
            "TARGET_BOOTLOADER_BOARD_NAME := kr070\n"
            "TARGET_OTA_ASSERT_DEVICE := 8063,Pixi4-7_WIFI,kr070\n"
            "TARGET_INIT_VENDOR_LIB := libinit_8063\n\n"
            "# Partition sizes (verified from /proc/dumchar_info)\n"
            "BOARD_BOOTIMAGE_PARTITION_SIZE := 16777216\n"
            "BOARD_RECOVERYIMAGE_PARTITION_SIZE := 16777216\n"
            "BOARD_SYSTEMIMAGE_PARTITION_SIZE := 2147483648\n"
            "BOARD_USERDATAIMAGE_PARTITION_SIZE := 4274520064\n"
            "BOARD_CACHEIMAGE_PARTITION_SIZE := 268435456\n"
            "BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE := ext4\n"
            "BOARD_FLASH_BLOCK_SIZE := 131072\n"
            "TARGET_USERIMAGES_USE_EXT4 := true\n"
            "TARGET_USERIMAGES_SPARSE_EXT_DISABLED := false\n\n"
            "BACKLIGHT_PATH := \"/sys/class/leds/lcd-backlight/brightness\"\n"
            "TARGET_USE_CUSTOM_LUN_FILE_PATH := /sys/devices/platform/mt_usb/musb-hdrc.0.auto/gadget/lun%d/file\n\n"
            "# Kernel (verified stock 3.18.22+ zImage + exact OT-8063 bootimg offsets)\n"
            "TARGET_PREBUILT_KERNEL := $(DEVICE_DIR)/prebuilt/zImage\n"
            "BOARD_KERNEL_CMDLINE :=\n"
            "BOARD_KERNEL_BASE := 0x80000000\n"
            "BOARD_KERNEL_PAGESIZE := 2048\n"
            "BOARD_CUSTOM_BOOTIMG_MK := $(DEVICE_DIR)/mkbootimg.mk\n"
            "BOARD_MKBOOTIMG_ARGS := --cmdline \"$(BOARD_KERNEL_CMDLINE)\" --base 0x80000000 --pagesize 2048 --kernel_offset 0x00008000 --ramdisk_offset 0x04000000 --second_offset 0x00f00000 --tags_offset 0x06900000 --board 1487836110\n\n"
            "# MTK flags\n"
            "BOARD_HAS_MTK_HARDWARE := true\n"
            "MTK_HARDWARE := true\n"
            "BOARD_HAS_MTK := true\n"
            "MTK_HWC_CHIP := mt8127\n"
            "MTK_HWC_SUPPORT := true\n"
            "MTK_WFD_SUPPORT := true\n"
            "MTK_PQ_SUPPORT := true\n"
            "MTK_ION_SUPPORT := true\n"
            "MTK_HDMI_SUPPORT := false\n"
            "MTK_SENSOR_SUPPORT := true\n\n"
            "TARGET_GLOBAL_CFLAGS += -mfpu=neon -mfloat-abi=softfp -DREFRESH_RATE=60 -DMTK_HARDWARE -DADD_LEGACY_ACQUIRE_BUFFER_SYMBOL -DNO_SECURE_DISCARD\n"
            "TARGET_GLOBAL_CPPFLAGS += -DMTK_HARDWARE -mfpu=neon -mfloat-abi=softfp\n\n"
            "# Graphics\n"
            "USE_OPENGL_RENDERER := true\n"
            "BOARD_EGL_CFG := $(DEVICE_DIR)/configs/egl.cfg\n"
            "TARGET_USES_C2D_COMPOSITION := true\n"
            "TARGET_USES_OVERLAY := true\n"
            "TARGET_USES_ION := true\n"
            "TARGET_DISPLAY_USE_RETIRE_FENCE := true\n"
            "MAX_EGL_CACHE_KEY_SIZE := 12*1024\n"
            "MAX_EGL_CACHE_SIZE := 1024*1024\n"
            "BOARD_EGL_NEEDS_HANDLE_VALUE := true\n"
            "TARGET_HAS_LEGACY_CAMERA_HAL1 := true\n"
            "TARGET_USES_MEDIA_EXTENSIONS := true\n"
            "TARGET_FORCE_HWC_FOR_VIRTUAL_DISPLAYS := true\n"
            "NUM_FRAMEBUFFER_SURFACE_BUFFERS := 3\n\n"
            "# WIFI (MediaTek WMT)\n"
            "BOARD_WLAN_DEVICE := MediaTek\n"
            "WPA_SUPPLICANT_VERSION := VER_0_8_X\n"
            "BOARD_HOSTAPD_DRIVER := NL80211\n"
            "BOARD_HOSTAPD_PRIVATE_LIB := lib_driver_cmd_mt66xx\n"
            "BOARD_WPA_SUPPLICANT_DRIVER := NL80211\n"
            "BOARD_WPA_SUPPLICANT_PRIVATE_LIB := lib_driver_cmd_mt66xx\n"
            "WIFI_DRIVER_FW_PATH_PARAM := /dev/wmtWifi\n"
            "WIFI_DRIVER_FW_PATH_AP := AP\n"
            "WIFI_DRIVER_FW_PATH_STA := STA\n"
            "WIFI_DRIVER_FW_PATH_P2P := P2P\n"
            "WIFI_DRIVER_STATE_CTRL_PARAM := /dev/wmtWifi\n"
            "WIFI_DRIVER_STATE_ON := 1\n"
            "WIFI_DRIVER_STATE_OFF := 0\n\n"
            "# Bluetooth\n"
            "BOARD_HAVE_BLUETOOTH := true\n"
            "BOARD_HAVE_BLUETOOTH_MTK := true\n"
            "BOARD_BLUETOOTH_DOES_NOT_USE_RFKILL := true\n"
            "BOARD_BLUETOOTH_BDROID_BUILDCFG_INCLUDE_DIR := $(DEVICE_DIR)/bluetooth\n\n"
            "# Recovery\n"
            "TARGET_RECOVERY_FSTAB := $(DEVICE_DIR)/recovery.fstab\n\n"
            "# Shims (Android 6.0 blobs use liblog, only libmtk_symbols needed if any symbol missing)\n"
            "TARGET_LDPRELOAD := libmtk_symbols.so\n"
            "LINKER_FORCED_SHIM_LIBS := /system/lib/egl/libGLES_mali.so|libmtk_symbols.so:/system/lib/libMtkOmxVenc.so|libmtk_symbols.so:/system/lib/libMtkOmxVdecEx.so|libmtk_symbols.so:/system/lib/libcam_utils.so|libmtk_symbols.so:/system/vendor/lib/libwvm.so|libmtk_symbols.so\n\n"
            "# SELinux\n"
            "BOARD_SECCOMP_POLICY := $(DEVICE_DIR)/seccomp\n"
            "BOARD_SEPOLICY_DIRS += $(DEVICE_DIR)/sepolicy\n"
        )

    # device.mk
    with open(os.path.join(DEVICE_OUT, "device.mk"), "w", newline="\n") as f:
        f.write(
            "LOCAL_PATH := device/alcatel/8063\n\n"
            "$(call inherit-product, $(SRC_TARGET_DIR)/product/languages_full.mk)\n\n"
            "DEVICE_PACKAGE_OVERLAYS += $(LOCAL_PATH)/overlay\n\n"
            "PRODUCT_AAPT_CONFIG := normal mdpi\n"
            "PRODUCT_AAPT_PREF_CONFIG := mdpi\n"
            "PRODUCT_AAPT_PREBUILT_DPI := mdpi\n\n"
            "TARGET_SCREEN_HEIGHT := 1024\n"
            "TARGET_SCREEN_WIDTH := 600\n\n"
            "PRODUCT_PROPERTY_OVERRIDES += \\\n"
            "    keyguard.no_require_sim=1 \\\n"
            "    ro.radio.use-ppp=no \\\n"
            "    ro.config.nocheckin=yes \\\n"
            "    ro.radio.noril=1 \\\n"
            "    ro.carrier=wifi-only \\\n"
            "    persist.radio.noril=1\n\n"
            "PRODUCT_COPY_FILES += \\\n"
            "    frameworks/native/data/etc/android.hardware.camera.xml:system/etc/permissions/android.hardware.camera.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.camera.front.xml:system/etc/permissions/android.hardware.camera.front.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.audio.low_latency.xml:system/etc/permissions/android.hardware.audio.low_latency.xml \\\n"
            "    frameworks/native/data/etc/tablet_core_hardware.xml:system/etc/permissions/tablet_core_hardware.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.wifi.xml:system/etc/permissions/android.hardware.wifi.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.wifi.direct.xml:system/etc/permissions/android.hardware.wifi.direct.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.sensor.accelerometer.xml:system/etc/permissions/android.hardware.sensor.accelerometer.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.jazzhand.xml:system/etc/permissions/android.hardware.touchscreen.multitouch.jazzhand.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.distinct.xml:system/etc/permissions/android.hardware.touchscreen.multitouch.distinct.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.xml:system/etc/permissions/android.hardware.touchscreen.multitouch.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.touchscreen.xml:system/etc/permissions/android.hardware.touchscreen.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.usb.accessory.xml:system/etc/permissions/android.hardware.usb.accessory.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.usb.host.xml:system/etc/permissions/android.hardware.usb.host.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.bluetooth.xml:system/etc/permissions/android.hardware.bluetooth.xml \\\n"
            "    frameworks/native/data/etc/android.hardware.bluetooth_le.xml:system/etc/permissions/android.hardware.bluetooth_le.xml \\\n"
            "    frameworks/native/data/etc/android.software.webview.xml:system/etc/permissions/android.software.webview.xml \\\n"
            "    frameworks/native/data/etc/android.software.sip.voip.xml:system/etc/permissions/android.software.sip.voip.xml\n\n"
            "PRODUCT_COPY_FILES += \\\n"
            "    frameworks/av/media/libstagefright/data/media_codecs_google_audio.xml:system/etc/media_codecs_google_audio.xml \\\n"
            "    frameworks/av/media/libstagefright/data/media_codecs_google_telephony.xml:system/etc/media_codecs_google_telephony.xml \\\n"
            "    frameworks/av/media/libstagefright/data/media_codecs_google_video_le.xml:system/etc/media_codecs_google_video_le.xml \\\n"
            "    $(LOCAL_PATH)/configs/media/media_codecs.xml:system/etc/media_codecs.xml \\\n"
            "    $(LOCAL_PATH)/configs/media/media_codecs_mediatek_video.xml:system/etc/media_codecs_mediatek_video.xml \\\n"
            "    $(LOCAL_PATH)/configs/media/media_codecs_mediatek_audio.xml:system/etc/media_codecs_mediatek_audio.xml \\\n"
            "    $(LOCAL_PATH)/configs/media/media_codecs_performance.xml:system/etc/media_codecs_performance.xml \\\n"
            "    $(LOCAL_PATH)/configs/media/media_profiles.xml:system/etc/media_profiles.xml \\\n"
            "    $(LOCAL_PATH)/configs/audio_policy.conf:system/etc/audio_policy.conf \\\n"
            "    $(LOCAL_PATH)/configs/audio_device.xml:system/etc/audio_device.xml \\\n"
            "    $(LOCAL_PATH)/configs/audio_effects.conf:system/etc/audio_effects.conf \\\n"
            "    $(LOCAL_PATH)/configs/bluetooth/bt_did.conf:system/etc/bluetooth/bt_did.conf \\\n"
            "    $(LOCAL_PATH)/configs/bluetooth/btconfig.xml:system/etc/bluetooth/btconfig.xml \\\n"
            "    $(LOCAL_PATH)/configs/wifi/p2p_supplicant_overlay.conf:system/etc/wifi/p2p_supplicant_overlay.conf \\\n"
            "    $(LOCAL_PATH)/configs/wifi/wpa_supplicant.conf:system/etc/wifi/wpa_supplicant.conf \\\n"
            "    $(LOCAL_PATH)/configs/wifi/wpa_supplicant_overlay.conf:system/etc/wifi/wpa_supplicant_overlay.conf \\\n"
            "    $(LOCAL_PATH)/configs/hostapd/hostapd_default.conf:system/etc/hostapd/hostapd_default.conf \\\n"
            "    $(LOCAL_PATH)/configs/hostapd/hostapd.accept:system/etc/hostapd/hostapd.accept \\\n"
            "    $(LOCAL_PATH)/configs/hostapd/hostapd.deny:system/etc/hostapd/hostapd.deny\n\n"
            "PRODUCT_COPY_FILES += $(call find-copy-subdir-files,*,$(LOCAL_PATH)/ramdisk,root)\n\n"
            "PRODUCT_PACKAGES += \\\n"
            "    audio.a2dp.default \\\n"
            "    bluetooth.default \\\n"
            "    charger_res_images \\\n"
            "    cm_charger_res_images \\\n"
            "    charger \\\n"
            "    power.default \\\n"
            "    libcurl \\\n"
            "    netd \\\n"
            "    Camera2 \\\n"
            "    ebtables \\\n"
            "    ethertypes \\\n"
            "    libmtk_symbols \\\n"
            "    lights.mt8127 \\\n"
            "    lib_driver_cmd_mt66xx \\\n"
            "    libwifi-hal-mt66xx \\\n"
            "    wifi_hal \\\n"
            "    libwpa_client \\\n"
            "    hostapd \\\n"
            "    wpa_supplicant \\\n"
            "    libbt-vendor\n\n"
            "$(call inherit-product-if-exists, vendor/alcatel/8063/8063-vendor.mk)\n"
        )

    # full_8063.mk & lineage.mk
    with open(os.path.join(DEVICE_OUT, "full_8063.mk"), "w", newline="\n") as f:
        f.write(
            "DEVICE_DIR := device/alcatel/8063\n\n"
            "$(call inherit-product, $(DEVICE_DIR)/device.mk)\n"
            "$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base.mk)\n\n"
            "PRODUCT_CHARACTERISTICS := tablet\n"
            "PRODUCT_DEVICE := 8063\n"
            "PRODUCT_NAME := full_8063\n"
            "PRODUCT_BRAND := TCL\n"
            "PRODUCT_MANUFACTURER := alcatel\n"
            "PRODUCT_MODEL := 8063\n"
        )

    with open(os.path.join(DEVICE_OUT, "lineage.mk"), "w", newline="\n") as f:
        f.write(
            "PRODUCT_RELEASE_NAME := Pixi4-7_WIFI\n\n"
            "$(call inherit-product, device/alcatel/8063/full_8063.mk)\n"
            "$(call inherit-product, vendor/cm/config/common_full_tablet_wifionly.mk)\n\n"
            "PRODUCT_DEVICE := 8063\n"
            "PRODUCT_NAME := lineage_8063\n"
            "PRODUCT_BRAND := TCL\n"
            "PRODUCT_MODEL := 8063\n"
            "PRODUCT_MANUFACTURER := alcatel\n"
            "PRODUCT_GMS_CLIENTID_BASE := android-alcatel\n"
        )

    print("Device tree generated at:", DEVICE_OUT)


if __name__ == "__main__":
    build_vendor_tree()
    build_device_tree()
