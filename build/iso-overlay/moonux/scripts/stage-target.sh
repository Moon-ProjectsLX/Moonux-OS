#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 MOONUX_MEDIA_DIR TARGET_ROOT" >&2
    exit 2
fi

MEDIA_ROOT="$(realpath -e "$1")"
TARGET_ROOT="$(realpath -m "$2")"

if [[ "$TARGET_ROOT" == "/" ]]; then
    echo "Refusing to write into the host root filesystem." >&2
    exit 1
fi

for item in keys repositories packages packages/release packages/installer; do
    [[ -d "$MEDIA_ROOT/$item" ]] || {
        echo "Missing media directory: $item" >&2
        exit 1
    }
done

install -D -m 0644 "$MEDIA_ROOT/keys/RPM-GPG-KEY-moonux" "$TARGET_ROOT/etc/pki/rpm-gpg/RPM-GPG-KEY-moonux"
install -D -m 0644 "$MEDIA_ROOT/keys/RPM-GPG-KEY-ryoku" "$TARGET_ROOT/etc/pki/rpm-gpg/RPM-GPG-KEY-ryoku"
install -D -m 0644 "$MEDIA_ROOT/keys/RPM-GPG-KEY-sdegler-hyprland" "$TARGET_ROOT/etc/pki/rpm-gpg/RPM-GPG-KEY-sdegler-hyprland"
install -D -m 0644 "$MEDIA_ROOT/repositories/ryoku.repo" "$TARGET_ROOT/etc/yum.repos.d/ryoku.repo"
install -D -m 0644 "$MEDIA_ROOT/repositories/hyprland-copr.repo" "$TARGET_ROOT/etc/yum.repos.d/hyprland-copr.repo"
install -D -m 0644 "$MEDIA_ROOT/packages/base.txt" "$TARGET_ROOT/etc/moonux/packages/base.txt"
install -D -m 0644 "$MEDIA_ROOT/packages/desktop.txt" "$TARGET_ROOT/etc/moonux/packages/desktop.txt"
install -D -m 0644 "$MEDIA_ROOT/packages/gaming.txt" "$TARGET_ROOT/etc/moonux/packages/gaming.txt"
mkdir -p "$TARGET_ROOT/root/moonux-release"
install -m 0644 "$MEDIA_ROOT/packages/release/moonux-release-identity-0.7-1.fc45.noarch.rpm" "$TARGET_ROOT/root/moonux-release/"
install -m 0644 "$MEDIA_ROOT/packages/release/moonux-release-common-0.7-1.fc45.noarch.rpm" "$TARGET_ROOT/root/moonux-release/"
mkdir -p "$TARGET_ROOT/root/moonux-installer"
install -m 0644 "$MEDIA_ROOT/packages/installer/moonux-installer-0.7-1.fc45.noarch.rpm" "$TARGET_ROOT/root/moonux-installer/"
install -D -m 0755 "$MEDIA_ROOT/scripts/install-release.sh" "$TARGET_ROOT/usr/local/sbin/moonux-install-release"
install -D -m 0755 "$MEDIA_ROOT/scripts/install-desktop.sh" "$TARGET_ROOT/usr/local/sbin/moonux-install-desktop"

echo "MOONUX installation files staged successfully in: $TARGET_ROOT"
