#!/system/bin/sh
am force-stop com.andrerinas.headunitrevived
sleep 1
for f in /data/data/com.andrerinas.headunitrevived/shared_prefs/*.xml; do
  if grep -qE 'native-ap-transport|wifi-direct-band|hotspot-band' "$f" 2>/dev/null; then
    sed \
      -e 's/name="native-ap-transport" value="[0-9]*"/name="native-ap-transport" value="0"/' \
      -e 's/name="wifi-direct-band" value="[0-9]*"/name="wifi-direct-band" value="1"/' \
      -e 's/name="hotspot-band" value="[0-9]*"/name="hotspot-band" value="1"/' \
      "$f" > "$f.tmp"
    mv "$f.tmp" "$f"
    chmod 0660 "$f"
    echo "UPDATED: $f"
    grep -E 'wifi-connection-mode|native-ap-transport|wifi-direct-band|hotspot-band' "$f"
  fi
done
