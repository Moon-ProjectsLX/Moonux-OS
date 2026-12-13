#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo "Usage: $0 TARGET_ROOT" >&2
    exit 2
fi

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_ROOT="$(realpath -m "$1")"

if [[ "$TARGET_ROOT" == "/" ]]; then
    echo "Refusing to stage into the host root filesystem." >&2
    exit 1
fi

install -D -m 0644 "$PROJECT_ROOT/build/iso-overlay/moonux/keys/RPM-GPG-KEY-ryoku" "$TARGET_ROOT/etc/pki/rpm-gpg/RPM-GPG-KEY-ryoku"
install -D -m 0644 "$PROJECT_ROOT/build/iso-overlay/moonux/keys/RPM-GPG-KEY-sdegler-hyprland" "$TARGET_ROOT/etc/pki/rpm-gpg/RPM-GPG-KEY-sdegler-hyprland"
install -D -m 0644 "$PROJECT_ROOT/build/repositories/ryoku.repo" "$TARGET_ROOT/etc/yum.repos.d/ryoku.repo"
install -D -m 0644 "$PROJECT_ROOT/build/repositories/hyprland-copr.repo" "$TARGET_ROOT/etc/yum.repos.d/hyprland-copr.repo"
install -D -m 0644 "$PROJECT_ROOT/build/repositories/fedora.repo" "$TARGET_ROOT/etc/yum.repos.d/fedora.repo"
install -D -m 0644 "$PROJECT_ROOT/build/repositories/fedora-updates.repo" "$TARGET_ROOT/etc/yum.repos.d/fedora-updates.repo"
install -D -m 0644 "$PROJECT_ROOT/build/repositories/fedora-cisco-openh264.repo" "$TARGET_ROOT/etc/yum.repos.d/fedora-cisco-openh264.repo"
install -D -m 0644 "$PROJECT_ROOT/build/iso-overlay/moonux/keys/RPM-GPG-KEY-fedora-45-primary" "$TARGET_ROOT/usr/share/pki/rpm-gpg/RPM-GPG-KEY-fedora-45-primary"

echo "MOONUX repository configuration staged in: $TARGET_ROOT"
