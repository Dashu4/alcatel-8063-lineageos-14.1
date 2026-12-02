$(call inherit-product, $(SRC_TARGET_DIR)/product/embedded.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

PRODUCT_COPY_FILES += \
    device/alcatel/8063/prebuilt/zImage:kernel

PRODUCT_DEVICE := 8063
PRODUCT_NAME := omni_8063
PRODUCT_BRAND := alcatel
PRODUCT_MANUFACTURER := alcatel
PRODUCT_MODEL := 8063
PRODUCT_RELEASE_NAME := Pixi4-7_WIFI

TARGET_SCREEN_HEIGHT := 1024
TARGET_SCREEN_WIDTH := 600
