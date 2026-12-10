#!/usr/bin/env bash
# Build the Windows download: a zip that runs offline in Edge, Chrome or Firefox.
# Usage: windows/make-zip.sh   (writes build/GypsyPrincessRescue-Windows.zip)
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -n 's/.*version = "\(.*\)";/\1/p' default.nix)
out=build/GypsyPrincessRescue-Windows
rm -rf "$out" "$out.zip"
mkdir -p "$out/windows"
cp -r www assets "$out/"
cp windows/launch.bat "$out/windows/"
printf '@echo off\r\nstart "" "%%~dp0www\\index.html"\r\n' > "$out/Start The Gypsy Princess Rescue.bat"
cp LICENSE "$out/LICENSE.txt"
sed 's/$/\r/' windows/README.md > "$out/README.txt"
(cd build && zip -qr -X "GypsyPrincessRescue-Windows.zip" GypsyPrincessRescue-Windows)
echo "Built $out.zip (version $version)"
