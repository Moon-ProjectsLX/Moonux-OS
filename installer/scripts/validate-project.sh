#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

printf '\n== Python syntax ==\n'
python3 -m compileall -q installer/moonux_installer installer/scripts installer/tests

printf '\n== Unit tests ==\n'
PYTHONPATH="$ROOT/installer:$ROOT/installer/runtime-overlay/usr/lib/python3.15/site-packages${PYTHONPATH:+:$PYTHONPATH}" \
    python3 -m unittest discover -s installer/tests -v

printf '\n== Shell syntax ==\n'
while IFS= read -r script; do
    bash -n "$script"
    printf 'OK: %s\n' "$script"
done < <(find build/iso-overlay/moonux/scripts build -maxdepth 1 -type f -name '*.sh' -print | sort)

printf '\n== Runtime overlay parity ==\n'
python3 installer/scripts/sync-runtime.py --check

printf '\nMOONUX source validation passed. This does not replace VM or hardware installation tests.\n'
