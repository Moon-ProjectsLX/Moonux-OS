#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOPDIR="$ROOT/build/rpmbuild-moonux-installer"

mkdir -p "$TOPDIR"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
cp -a "$ROOT/packaging/moonux-installer/SOURCES/moonux_installer" "$TOPDIR/SOURCES/"
cp -a "$ROOT/packaging/moonux-installer/SOURCES/systemd" "$TOPDIR/SOURCES/"
cp "$ROOT/packaging/moonux-installer/SPECS/moonux-installer.spec" "$TOPDIR/SPECS/"

rpmbuild --define "_topdir $TOPDIR" -ba "$TOPDIR/SPECS/moonux-installer.spec"
