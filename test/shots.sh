#!/bin/bash
set -u
export DISPLAY=:99
cd /downloads/tiana
rm -rf ~/.config/Tiana shots && mkdir -p shots
Xvfb :99 -screen 0 1400x920x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
XPID=$!
sleep 2
xfwm4 --replace --sm-client-disable >/tmp/wm.log 2>&1 &
WM=$!
sleep 3
TIANA_CAPTURE=/downloads/tiana/shots ./node_modules/.bin/electron . --no-sandbox --disable-gpu --disable-dev-shm-usage 2>&1 | grep -E '^\[capture\]'
kill $WM 2>/dev/null; kill $XPID 2>/dev/null
ls shots
