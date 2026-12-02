#!/usr/bin/env python3
"""Inspect and unpack an Android / MediaTek boot.img or recovery.img."""
import argparse
import gzip
import io
import os
import struct
import sys

ANDROID_MAGIC = b"ANDROID!"
MTK_MAGIC = b"\x88\x16\x88\x58"


def align(val: int, page_size: int) -> int:
    return ((val + page_size - 1) // page_size) * page_size


def parse_mtk_header(blob: bytes):
    if len(blob) >= 512 and blob[:4] == MTK_MAGIC:
        size = struct.unpack_from("<I", blob, 4)[0]
        name = blob[8:40].split(b"\x00", 1)[0].decode("ascii", errors="replace")
        return True, size, name, blob[512:]
    return False, len(blob), "", blob


def inspect_image(path: str, out_dir: str | None) -> None:
    with open(path, "rb") as f:
        data = f.read()

    if data[:8] != ANDROID_MAGIC:
        print(f"ERROR: {path} does not start with ANDROID! magic (got {data[:16]!r}).")
        print("Note: If this is a 2GB ext4 dump of mmcblk0p7 (/system), it is NOT boot.img.")
        sys.exit(1)

    (
        kernel_size,
        kernel_addr,
        ramdisk_size,
        ramdisk_addr,
        second_size,
        second_addr,
        tags_addr,
        page_size,
        dt_size,
        os_version,
    ) = struct.unpack_from("<10I", data, 8)
    name = data[48:64].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    cmdline = data[64:576].split(b"\x00", 1)[0].decode("ascii", errors="replace")

    base = kernel_addr - 0x00008000
    print(f"File: {path}")
    print(f"  page_size     : {page_size}")
    print(f"  board_name    : {name!r}")
    print(f"  cmdline       : {cmdline!r}")
    print(f"  inferred base : 0x{base:08x}")
    print(f"  kernel_addr   : 0x{kernel_addr:08x} (offset 0x{kernel_addr - base:08x}, size {kernel_size})")
    print(f"  ramdisk_addr  : 0x{ramdisk_addr:08x} (offset 0x{ramdisk_addr - base:08x}, size {ramdisk_size})")
    print(f"  second_addr   : 0x{second_addr:08x} (offset 0x{second_addr - base:08x}, size {second_size})")
    print(f"  tags_addr     : 0x{tags_addr:08x} (offset 0x{tags_addr - base:08x})")
    print(f"  dt_size       : {dt_size}, os_version_raw: 0x{os_version:08x}")

    k_off = page_size
    r_off = k_off + align(kernel_size, page_size)
    s_off = r_off + align(ramdisk_size, page_size)

    k_raw = data[k_off : k_off + kernel_size]
    r_raw = data[r_off : r_off + ramdisk_size]

    k_mtk, k_real_sz, k_tag, k_payload = parse_mtk_header(k_raw)
    r_mtk, r_real_sz, r_tag, r_payload = parse_mtk_header(r_raw)
    print(f"  MTK kernel hdr: {k_mtk} (tag={k_tag!r}, payload={k_real_sz} bytes)")
    print(f"  MTK ramdisk hdr: {r_mtk} (tag={r_tag!r}, payload={r_real_sz} bytes)")

    mkargs = (
        f'--cmdline "{cmdline}" --base 0x{base:08x} --pagesize {page_size} '
        f'--kernel_offset 0x{kernel_addr - base:08x} --ramdisk_offset 0x{ramdisk_addr - base:08x} '
        f'--second_offset 0x{second_addr - base:08x} --tags_offset 0x{tags_addr - base:08x}'
    )
    if name:
        mkargs += f" --board {name}"
    print(f"  BOARD_MKBOOTIMG_ARGS := {mkargs}")

    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "zImage"), "wb") as f:
            f.write(k_payload[:k_real_sz])
        with open(os.path.join(out_dir, "ramdisk.cpio.gz"), "wb") as f:
            f.write(r_payload[:r_real_sz])
        if second_size:
            with open(os.path.join(out_dir, "second.img"), "wb") as f:
                f.write(data[s_off : s_off + second_size])
        # Try listing gzip cpio entries (newc)
        try:
            cpio = gzip.GzipFile(fileobj=io.BytesIO(r_payload[:r_real_sz])).read()
            with open(os.path.join(out_dir, "ramdisk.cpio"), "wb") as f:
                f.write(cpio)
            print(f"  Extracted zImage + ramdisk.cpio ({len(cpio)} bytes) -> {out_dir}")
        except Exception as exc:
            print(f"  Extracted zImage + ramdisk raw (gzip decode skipped: {exc}) -> {out_dir}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("image", help="Path to bootimg.img or recovery.img")
    p.add_argument("-o", "--out", help="Optional directory to extract kernel and ramdisk")
    args = p.parse_args()
    inspect_image(args.image, args.out)
