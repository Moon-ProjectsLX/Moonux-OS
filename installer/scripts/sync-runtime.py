#!/usr/bin/env python3
"""Synchronize the editable installer source into its bootable runtime overlay."""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "installer" / "moonux_installer"
RUNTIME = ROOT / "installer" / "runtime-overlay" / "usr" / "share" / "moonux-installer" / "moonux_installer"
SOURCE_PACKAGES = ROOT / "system" / "packages"
RUNTIME_PACKAGES = ROOT / "installer" / "runtime-overlay" / "usr" / "share" / "moonux-installer" / "packages"
ISO_PACKAGES = ROOT / "build" / "iso-overlay" / "moonux" / "packages"
REPOSITORY_SOURCE = ROOT / "build" / "repositories"
REPOSITORY_DEST = ROOT / "build" / "iso-overlay" / "moonux" / "repositories"
RELEASE_RPM_SOURCES = (
    ROOT / "packaging" / "moonux-release" / "RPMS" / "noarch" / "moonux-release-common-0.1-1.fc45.noarch.rpm",
    ROOT / "packaging" / "release-identity" / "RPMS" / "noarch" / "moonux-release-identity-0.1-1.fc45.noarch.rpm",
)
RELEASE_RPM_DEST = ISO_PACKAGES / "release"
DEFAULT_TARGET = ROOT / "installer" / "runtime-overlay" / "etc" / "systemd" / "system" / "default.target"
DEFAULT_TARGET_VALUE = "/usr/lib/systemd/system/moonux-installer.target"


def compare_or_copy(source: Path, destination: Path, check: bool) -> bool:
    if check:
        return destination.is_file() and source.read_bytes() == destination.read_bytes()
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check for drift without changing files")
    args = parser.parse_args()

    if not SOURCE.is_dir() or not SOURCE_PACKAGES.is_dir():
        parser.error("run this script from a complete MOONUX source tree")

    ok = True
    for source in sorted(SOURCE.glob("*.py")):
        destination = RUNTIME / source.name
        same = compare_or_copy(source, destination, args.check)
        if not same:
            print(("OUT OF DATE: " if args.check else "SYNCED: ") + str(destination.relative_to(ROOT)))
            ok = False

    for source in sorted(SOURCE_PACKAGES.glob("*.txt")):
        for destination_dir in (RUNTIME_PACKAGES, ISO_PACKAGES):
            destination = destination_dir / source.name
            same = compare_or_copy(source, destination, args.check)
            if not same:
                print(("OUT OF DATE: " if args.check else "SYNCED: ") + str(destination.relative_to(ROOT)))
                ok = False

    for source in sorted(REPOSITORY_SOURCE.glob("*.repo")):
        destination = REPOSITORY_DEST / source.name
        same = compare_or_copy(source, destination, args.check)
        if not same:
            print(("OUT OF DATE: " if args.check else "SYNCED: ") + str(destination.relative_to(ROOT)))
            ok = False

    for source in RELEASE_RPM_SOURCES:
        destination = RELEASE_RPM_DEST / source.name
        same = compare_or_copy(source, destination, args.check)
        if not same:
            print(("OUT OF DATE: " if args.check else "SYNCED: ") + str(destination.relative_to(ROOT)))
            ok = False

    if args.check:
        if not DEFAULT_TARGET.is_symlink() or str(DEFAULT_TARGET.readlink()) != DEFAULT_TARGET_VALUE:
            print("OUT OF DATE: installer runtime default.target symlink")
            ok = False
    else:
        DEFAULT_TARGET.parent.mkdir(parents=True, exist_ok=True)
        if DEFAULT_TARGET.exists() and not DEFAULT_TARGET.is_symlink():
            print(f"Refusing to replace non-symlink: {DEFAULT_TARGET}", file=sys.stderr)
            return 2
        if DEFAULT_TARGET.is_symlink():
            DEFAULT_TARGET.unlink()
        DEFAULT_TARGET.symlink_to(DEFAULT_TARGET_VALUE)
        print("SYNCED: installer runtime default.target")

    for cache in (RUNTIME / "__pycache__",):
        if cache.exists() and not args.check:
            shutil.rmtree(cache)
    if not ok:
        return 1
    print("Runtime overlay is synchronized." if args.check else "Runtime overlay synchronization complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
