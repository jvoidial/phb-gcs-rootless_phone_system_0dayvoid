#!/usr/bin/env bash
# Fetch country IPv4 CIDR lists for Iron Dome geo-blocking.
# Usage: fetch_geoip.sh [CC ...]   (default: $PHB_GEO_BLOCK_COUNTRIES or "RU IR")
set -u

DIR="${PHB_GEOIP_DIR:-$HOME/.phb/state/geoip}"
COUNTRIES="${*:-${PHB_GEO_BLOCK_COUNTRIES:-RU IR}}"
mkdir -p "$DIR"

for cc in $COUNTRIES; do
  lc="$(printf '%s' "$cc" | tr 'A-Z' 'a-z')"
  url="https://www.ipdeny.com/ipblocks/data/aggregated/${lc}-aggregated.zone"
  if curl -fsSL "$url" -o "$DIR/${lc}.txt"; then
    echo "fetched $cc ($(wc -l < "$DIR/${lc}.txt" | tr -d ' ') ranges)"
  else
    echo "failed $cc"
  fi
done

echo "lists in $DIR; enable with PHB_GEO_BLOCK=1 PHB_GEO_BLOCK_COUNTRIES=${COUNTRIES// /,}"
