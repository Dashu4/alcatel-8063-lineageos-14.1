# LineageOS OTA releasetools extension for Alcatel OT-8063 (MT8127 raw bootimg offset)
import common


def FullOTA_InstallEnd(info):
    info.script.Print("Flashing boot image to OT-8063 bootimg offset (0x01d80000)...")
    info.script.AppendExtra(
        'run_program("/sbin/sh", "-c", '
        '"test -s /tmp/boot_target.img && '
        'dd if=/tmp/boot_target.img of=/dev/block/mmcblk0 bs=4096 seek=7552 && '
        'sync && rm -f /tmp/boot_target.img") == 0 || '
        'abort("E900: Failed to write boot.img to bootimg offset 0x01d80000");'
    )
