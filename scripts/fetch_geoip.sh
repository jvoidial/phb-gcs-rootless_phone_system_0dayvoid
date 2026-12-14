#!/usr/bin/env bash
# Fetch country IPv4 CIDR lists for Iron Dome geo-blocking.
# Usage: fetch_geoip.sh [CC ...]   (default: $PHB_GEO_BLOCK_COUNTRIES or "RU IR")
set -u

DIR="${PHB_GEOIP_DIR:-${PHB_HOME:-$HOME/.phb}/state/geoip}"
COUNTRIES="${*:-${PHB_GEO_BLOCK_COUNTRIES:-RU IR}}"
mkdir -p "$DIR"

for cc in $COUNTRIES; do
  lc="$(printf '%s' "$cc" | tr 'A-Z' 'a-z')"
  tmp="$DIR/${lc}.txt.tmp"
  : > "$tmp"
  ok=0
  for url in \
    "https://www.ipdeny.com/ipblocks/data/aggregated/${lc}-aggregated.zone" \
    "https://www.ipdeny.com/ipv6/ipaddresses/aggregated/${lc}-aggregated.zone"; do
    if curl -fsSL "$url" >> "$tmp"; then
      ok=1
    fi
  done
  if [ "$ok" -eq 1 ] && [ -s "$tmp" ]; then
    mv "$tmp" "$DIR/${lc}.txt"
    echo "fetched $cc ($(wc -l < "$DIR/${lc}.txt" | tr -d ' ') ranges, IPv4+IPv6)"
  else
    rm -f "$tmp"
    echo "failed $cc"
  fi
done

echo "lists in $DIR; enable with PHB_GEO_BLOCK=1 PHB_GEO_BLOCK_COUNTRIES=${COUNTRIES// /,}"
