#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "== Synchronizing installer runtime =="
python3 installer/scripts/sync-runtime.py

echo "== Building and staging installer RPM =="
bash packaging/moonux-installer/build-rpm.sh

echo "== Running release validation =="
bash installer/scripts/validate-project.sh

echo "== Release preflight finished =="
echo "RPM built and staged. ISO and installation are not yet certified."
