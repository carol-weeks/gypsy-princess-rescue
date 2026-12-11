#!/usr/bin/env bash
# Plays the built GTK3 game on a hidden screen. Safe for a screen reader user:
# no real DISPLAY, no accessibility bus, and private HOME and XDG folders.
# Usage: nix-build && ./test_gui.sh
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(readlink -f "$here/result")
work=$(mktemp -d /tmp/gpr-gui.XXXX)
chmod 700 "$work"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/bin" "$work/home" "$work/run"
printf '#!/bin/sh\necho "$@" >> %s/spoken\n' "$work" > "$work/bin/spd-say"
chmod +x "$work/bin/spd-say"
xvfb=$(nix-build '<nixpkgs>' -A xvfb-run --no-out-link 2>/dev/null | tail -1)
# Turn the binary wrapper's settings into a shell script that runs the test driver.
python3 - "$app/bin/gypsy-princess-rescue" "$here/test_gui_driver.py" > "$work/run.sh" <<'PY'
import sys, shlex
d = open(sys.argv[1], 'rb').read().decode('latin1')
args = shlex.split(d[d.index("makeCWrapper '"):].split("\n\n")[0].replace("\\\n", " "))[1:]
prog, rest, out, i = args[0], args[1:], ["#!/bin/sh"], 0
while i < len(rest):
    a = rest[i]
    if a in ("--prefix", "--suffix"):
        v, _, val = rest[i+1:i+4]; i += 4
        out.append(f'export {v}="{val}${{{v}:+:${v}}}"' if a == "--prefix" else f'export {v}="${{{v}:+${v}:}}{val}"')
    elif a == "--set": out.append(f'export {rest[i+1]}="{rest[i+2]}"'); i += 3
    elif a == "--set-default": out.append(f'export {rest[i+1]}="${{{rest[i+1]}:-{rest[i+2]}}}"'); i += 3
    elif a == "--add-flags": i += 2
    else: raise SystemExit("unknown wrapper flag " + a)
out.append(f'exec {prog} {sys.argv[2]}')
print("\n".join(out))
PY
chmod +x "$work/run.sh"
env -i PATH="$work/bin:$xvfb/bin:$PATH" \
  HOME="$work/home" XDG_DATA_HOME="$work/home/data" XDG_CONFIG_HOME="$work/home/config" \
  XDG_RUNTIME_DIR="$work/run" NO_AT_BRIDGE=1 GAME_DIR="$app/share/gypsy-princess-rescue" \
  dbus-run-session -- xvfb-run -a "$work/run.sh"
spoken=0
[ -f "$work/spoken" ] && spoken=$(wc -l < "$work/spoken")
echo "Computer voice lines spoken without being asked: $spoken"
[ "$spoken" -eq 0 ]
