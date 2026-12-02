DEVICE_DIR := device/alcatel/8063

$(call inherit-product, $(DEVICE_DIR)/device.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base.mk)

PRODUCT_CHARACTERISTICS := tablet
PRODUCT_DEVICE := 8063
PRODUCT_NAME := full_8063
PRODUCT_BRAND := TCL
PRODUCT_MANUFACTURER := alcatel
PRODUCT_MODEL := 8063
