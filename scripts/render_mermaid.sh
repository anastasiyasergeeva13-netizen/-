#!/usr/bin/env bash
# Render a Mermaid .mmd file to SVG (and PNG when possible).
# Dual strategy: prefer local `mmdc` (@mermaid-js/mermaid-cli); if absent, fall
# back to the Kroki HTTP API (curl only, zero install).
#
# Usage: scripts/render_mermaid.sh <input.mmd> [output_basename]
set -euo pipefail

IN="${1:?usage: render_mermaid.sh <input.mmd> [output_basename]}"
BASE="${2:-${IN%.mmd}}"
OUT_SVG="${BASE}.svg"
OUT_PNG="${BASE}.png"

# make sure a node global bin is on PATH (common locations)
export PATH="/opt/node22/bin:$(npm config get prefix 2>/dev/null)/bin:$PATH"

PCFG="$(dirname "$0")/puppeteer-config.json"   # --no-sandbox for root/CI

if command -v mmdc >/dev/null 2>&1; then
  echo "[render] using local mmdc ($(mmdc --version 2>/dev/null))"
  mmdc -p "$PCFG" -i "$IN" -o "$OUT_SVG" -t dark -b transparent
  mmdc -p "$PCFG" -i "$IN" -o "$OUT_PNG" -t dark -b transparent -s 2 || \
    echo "[render] PNG step skipped (svg ok)"
  echo "[render] wrote $OUT_SVG"
else
  echo "[render] mmdc not found -> Kroki HTTP fallback"
  # Kroki: base64url-encode + deflate is the robust path, but Kroki also accepts
  # a plain POST of the source. Use POST to avoid client-side compression deps.
  curl -sf -X POST --data-binary "@${IN}" \
    -H "Content-Type: text/plain" \
    https://kroki.io/mermaid/svg -o "$OUT_SVG"
  echo "[render] wrote $OUT_SVG via Kroki"
fi
