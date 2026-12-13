#!/usr/bin/env bash
set -euo pipefail

RPM_DIR=/root/moonux-release

IDENTITY="$RPM_DIR/moonux-release-identity-0.7-1.fc45.noarch.rpm"
COMMON="$RPM_DIR/moonux-release-common-0.7-1.fc45.noarch.rpm"

for package in "$IDENTITY" "$COMMON"; do
    if [[ ! -f "$package" ]]; then
        echo "Missing MOONUX release package: $package" >&2
        exit 1
    fi
done

MOONUX_KEY=/etc/pki/rpm-gpg/RPM-GPG-KEY-moonux

if [[ ! -f "$MOONUX_KEY" ]]; then
    echo "Missing MOONUX RPM signing public key: $MOONUX_KEY" >&2
    exit 1
fi

echo "Importing MOONUX release signing key..."
rpm --import "$MOONUX_KEY"

echo "Installing MOONUX OS release identity with signature verification..."
dnf5 install -y "$IDENTITY" "$COMMON"

echo "Verifying MOONUX OS identity..."
grep -q "^ID=moonux$" /usr/lib/os-release
grep -q "^PRETTY_NAME=\"MOONUX OS 0.7 Beta\"$" /usr/lib/os-release
cat /usr/lib/os-release

echo "MOONUX OS release installation completed."
