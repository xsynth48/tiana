#!/bin/bash
# Build the portable Windows folder + zip from any OS with node, curl, unzip, 7z.
set -euo pipefail
cd "$(dirname "$0")"
VER=$(node -p "require('./node_modules/electron/package.json').version")
OUT=dist/Tiana-win32-x64
rm -rf "$OUT" && mkdir -p "$OUT"
if [ ! -f /tmp/electron-win.zip ]; then
  curl -sSL -o /tmp/electron-win.zip \
    "https://github.com/electron/electron/releases/download/v$VER/electron-v$VER-win32-x64.zip"
fi
unzip -q /tmp/electron-win.zip -d "$OUT"
rm -f "$OUT/resources/default_app.asar"
mkdir -p "$OUT/resources/app"
cp package.json LICENSE "$OUT/resources/app/"
cp -r app "$OUT/resources/app/"
cp LICENSE "$OUT/LICENSE.txt"
cp packaging/LIRE-MOI.txt "$OUT/LIRE-MOI.txt"
mv "$OUT/electron.exe" "$OUT/Tiana.exe"
node test/patch-exe.js "$OUT/Tiana.exe" app/assets/icon.ico
rm -f dist/Tiana-1.0.2-win64.zip
( cd dist && 7z a -tzip -mx=3 -bso0 Tiana-1.0.2-win64.zip Tiana-win32-x64 )
sha256sum dist/Tiana-1.0.2-win64.zip
