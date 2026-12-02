#include <stdlib.h>
#include "vendor_init.h"
#include "property_service.h"
#include "log.h"
#include "util.h"
#define _REALLY_INCLUDE_SYS__SYSTEM_PROPERTIES_H_
#include <sys/_system_properties.h>

void property_override(char const prop[], char const value[]) {
    prop_info *pi = (prop_info*) __system_property_find(prop);
    if (pi) __system_property_update(pi, value, strlen(value));
    else __system_property_add(prop, strlen(prop), value, strlen(value));
}

void vendor_load_properties() {
    property_override("ro.product.model", "8063");
    property_override("ro.product.device", "Pixi4-7_WIFI");
    property_override("ro.product.brand", "TCL");
    property_override("ro.product.manufacturer", "alcatel");
}
