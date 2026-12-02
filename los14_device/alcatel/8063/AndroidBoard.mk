LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
ALL_PREBUILT += $(INSTALLED_KERNEL_TARGET)

$(TARGET_OUT_INTERMEDIATES)/KERNEL_OBJ/usr:
	@echo "Installing MT8127 kernel UAPI headers into $@"
	@mkdir -p $(TARGET_OUT_INTERMEDIATES)/KERNEL_OBJ
	$(MAKE) -C kernel/alcatel/ttab O=$(abspath $(TARGET_OUT_INTERMEDIATES)/KERNEL_OBJ) ARCH=arm headers_install

-include vendor/alcatel/8063/AndroidBoardVendor.mk
