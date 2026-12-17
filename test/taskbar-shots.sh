#!/bin/bash
# Launch Tiana in a real X11 session with a taskbar (tint2) and capture it.
set -u
export DISPLAY=:99
cd "$(dirname "$0")/.."
mkdir -p shots
pkill -f "Xvfb :99" 2>/dev/null; sleep 1
Xvfb :99 -screen 0 1400x900x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
XPID=$!
sleep 2
xfwm4 --replace --sm-client-disable >/tmp/wm.log 2>&1 &
WM=$!
sleep 2
mkdir -p ~/.config/tint2
if [ ! -f ~/.config/tint2/tint2rc ]; then
  tint2 --write-config ~/.config/tint2/tint2rc >/dev/null 2>&1 || true
fi
tint2 >/tmp/tint2.log 2>&1 &
TB=$!
sleep 2
./node_modules/.bin/electron . --no-sandbox --disable-gpu --disable-dev-shm-usage >/tmp/tiana.log 2>&1 &
APP=$!
sleep 18
xwd -root -silent > /tmp/root.xwd 2>/tmp/xwd.log && python3 test/xwd2png.py /tmp/root.xwd shots/taskbar-full.png
xdotool search --name "Tiana" | head -3 > /tmp/wins.txt
xdotool getwindowgeometry "$(head -1 /tmp/wins.txt)" > /tmp/geo.txt 2>/dev/null
echo "--- windows ---"; cat /tmp/wins.txt; echo "--- geo ---"; cat /tmp/geo.txt
kill $APP 2>/dev/null; sleep 1
kill $TB 2>/dev/null; kill $WM 2>/dev/null; kill $XPID 2>/dev/null
ls -la shots/taskbar-full.png 2>/dev/null
