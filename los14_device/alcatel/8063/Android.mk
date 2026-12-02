LOCAL_PATH := $(call my-dir)

ifeq ($(TARGET_DEVICE),8063)
include $(call all-makefiles-under,$(LOCAL_PATH))
endif
