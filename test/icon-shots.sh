#!/bin/bash
# Capture Tiana with the new icon: clean window + real taskbar (tint2) crops.
set -u
export DISPLAY=:99
cd "$(dirname "$0")/.."
OUT=shots/icon
rm -rf "$OUT"; mkdir -p "$OUT"
pkill -f "Xvfb :99" 2>/dev/null; sleep 1
Xvfb :99 -screen 0 1400x900x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
XPID=$!
sleep 2
xfwm4 --replace --sm-client-disable >/tmp/wm.log 2>&1 &
WM=$!
sleep 2
mkdir -p ~/.config/tint2
[ -f ~/.config/tint2/tint2rc ] || tint2 --write-config ~/.config/tint2/tint2rc >/dev/null 2>&1 || true
tint2 >/tmp/tint2.log 2>&1 &
TB=$!
sleep 2
TIANA_CAPTURE="$PWD/$OUT" TIANA_CAPTURE_TABS=chatgpt ./node_modules/.bin/electron . \
  --no-sandbox --disable-gpu --disable-dev-shm-usage >/tmp/tiana-capture.log 2>&1
kill $TB 2>/dev/null; kill $WM 2>/dev/null; kill $XPID 2>/dev/null
ls -la "$OUT"
