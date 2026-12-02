# MediaTek 512-byte header wrapper for OT-8063 (MT8127) boot and recovery images

define make_mtk_header
  perl -e 'print pack("a4 L a32 a472", "\x88\x16\x88\x58", $$ARGV[0], $$ARGV[1], "\xFF"x472)' $(1) $(2) > $(3)
endef

$(INSTALLED_KERNEL_TARGET).mtk.header: $(strip $(INSTALLED_KERNEL_TARGET))
	set -e; size=$$(stat --format "%s" "$(strip $(INSTALLED_KERNEL_TARGET))"); \
		test "$$size" -gt 0; \
		$(call make_mtk_header, $$size, "KERNEL", $@)

$(INSTALLED_KERNEL_TARGET).mtk: $(INSTALLED_KERNEL_TARGET).mtk.header
	cat $(INSTALLED_KERNEL_TARGET).mtk.header $(strip $(INSTALLED_KERNEL_TARGET)) > $@

$(INSTALLED_RAMDISK_TARGET).mtk.header: $(strip $(INSTALLED_RAMDISK_TARGET))
	set -e; size=$$(stat --format "%s" "$(strip $(INSTALLED_RAMDISK_TARGET))"); \
		test "$$size" -gt 0; \
		$(call make_mtk_header, $$size, "ROOTFS", $@)

$(INSTALLED_RAMDISK_TARGET).mtk: $(INSTALLED_RAMDISK_TARGET).mtk.header
	cat $(INSTALLED_RAMDISK_TARGET).mtk.header $(strip $(INSTALLED_RAMDISK_TARGET)) > $@

$(PRODUCT_OUT)/recovery_kernel.mtk.header: $(strip $(recovery_kernel))
	set -e; size=$$(stat --format "%s" "$(strip $(recovery_kernel))"); \
		test "$$size" -gt 0; \
		$(call make_mtk_header, $$size, "KERNEL", $@)

$(PRODUCT_OUT)/recovery_kernel.mtk: $(PRODUCT_OUT)/recovery_kernel.mtk.header
	cat $(PRODUCT_OUT)/recovery_kernel.mtk.header $(strip $(recovery_kernel)) > $@

$(recovery_ramdisk).mtk.header: $(strip $(recovery_ramdisk))
	set -e; size=$$(stat --format "%s" "$(strip $(recovery_ramdisk))"); \
		test "$$size" -gt 0; \
		$(call make_mtk_header, $$size, "RECOVERY", $@)

$(recovery_ramdisk).mtk: $(MKBOOTIMG) $(recovery_ramdisk).mtk.header
	cat $(recovery_ramdisk).mtk.header $(strip $(recovery_ramdisk)) > $@

INTERNAL_MTK_BOOTIMAGE_ARGS := \
	--kernel $(INSTALLED_KERNEL_TARGET).mtk \
	--ramdisk $(INSTALLED_RAMDISK_TARGET).mtk

$(INSTALLED_BOOTIMAGE_TARGET): $(MKBOOTIMG) $(INSTALLED_RAMDISK_TARGET).mtk $(INSTALLED_KERNEL_TARGET).mtk
	$(call pretty,"Target boot image: $@")
	$(MKBOOTIMG) $(INTERNAL_MTK_BOOTIMAGE_ARGS) $(BOARD_MKBOOTIMG_ARGS) --output $@
	$(hide) $(call assert-max-image-size,$@,$(BOARD_BOOTIMAGE_PARTITION_SIZE),raw)

INTERNAL_MTK_RECOVERYIMAGE_ARGS := \
	--kernel $(PRODUCT_OUT)/recovery_kernel.mtk \
	--ramdisk $(recovery_ramdisk).mtk

$(INSTALLED_RECOVERYIMAGE_TARGET): $(MKBOOTIMG) $(recovery_ramdisk).mtk $(PRODUCT_OUT)/recovery_kernel.mtk
	$(call pretty,"Target recovery image: $@")
	$(MKBOOTIMG) $(INTERNAL_MTK_RECOVERYIMAGE_ARGS) $(BOARD_MKBOOTIMG_ARGS) --output $@
	$(hide) $(call assert-max-image-size,$@,$(BOARD_RECOVERYIMAGE_PARTITION_SIZE),raw)
