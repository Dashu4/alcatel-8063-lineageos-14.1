#!/usr/bin/env bash
set -euo pipefail
OUT="/mnt/c/Users/Phoenix Solutions/.gemini/antigravity/scratch/alcatel-8063-rom/out/cacerts"
mkdir -p "$OUT"
rm -f "$OUT"/*.0
for f in /usr/share/ca-certificates/mozilla/*ISRG*.crt /usr/share/ca-certificates/mozilla/*GTS*.crt /usr/share/ca-certificates/mozilla/*GlobalSign*.crt; do
  [ -f "$f" ] || continue
  h=$(openssl x509 -inform PEM -subject_hash_old -in "$f" | head -1)
  openssl x509 -inform PEM -outform PEM -in "$f" > "$OUT/$h.0"
  echo "$h.0 -> $(basename "$f")"
done
