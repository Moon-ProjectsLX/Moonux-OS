#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOPDIR="$ROOT/build/rpmbuild-moonux-installer"

rm -rf "$TOPDIR"
mkdir -p "$TOPDIR"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
cp -a "$ROOT/installer/moonux_installer" "$TOPDIR/SOURCES/"
mkdir -p "$TOPDIR/SOURCES/systemd"
cp "$ROOT/installer/runtime-overlay/usr/lib/systemd/system/moonux-installer.service" "$ROOT/installer/runtime-overlay/usr/lib/systemd/system/moonux-installer.target" "$TOPDIR/SOURCES/systemd/"
cp "$ROOT/packaging/moonux-installer/SPECS/moonux-installer.spec" "$TOPDIR/SPECS/"

rpmbuild --define "_topdir $TOPDIR" -ba "$TOPDIR/SPECS/moonux-installer.spec"

MEDIA_DIR="$ROOT/build/iso-overlay/moonux/packages/installer"
mkdir -p "$MEDIA_DIR"
find "$MEDIA_DIR" -maxdepth 1 -type f -name "moonux-installer-*.rpm" -delete
find "$TOPDIR/RPMS" -type f -name "moonux-installer-*.rpm" -exec install -m 0644 {} "$MEDIA_DIR/" \;
echo "MOONUX installer RPM staged for ISO media."
