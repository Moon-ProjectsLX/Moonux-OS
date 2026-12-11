#!/usr/bin/env bash
set -euo pipefail

MANIFEST=/etc/moonux/packages/desktop.txt

if [[ ! -f "$MANIFEST" ]]; then
    echo "Desktop package manifest missing: $MANIFEST" >&2
    exit 1
fi

mapfile -t packages < <(sed "s/#.*//; /^[[:space:]]*$/d" "$MANIFEST")

if [[ ${#packages[@]} -eq 0 ]]; then
    echo "Desktop package manifest is empty." >&2
    exit 1
fi

echo "Installing MOONUX desktop packages..."
dnf --refresh -y install "${packages[@]}"

echo "Enabling essential services..."
systemctl --root=/ enable NetworkManager.service sddm.service bluetooth.service firewalld.service

echo "Setting graphical boot as default..."
ln -sfn /usr/lib/systemd/system/graphical.target /etc/systemd/system/default.target

if [[ "$(readlink /etc/systemd/system/default.target)" != "/usr/lib/systemd/system/graphical.target" ]]; then
    echo "Failed to configure graphical boot target." >&2
    exit 1
fi

GAMING_CHOICE=/etc/moonux/gaming-choice
GAMING_MANIFEST=/etc/moonux/packages/gaming.txt
if [[ ! -s "$GAMING_CHOICE" ]]; then
    echo "Gaming setup choice is missing." >&2
    exit 1
fi
choice="$(<"$GAMING_CHOICE")"
case "$choice" in
    yes)
        if [[ ! -f "$GAMING_MANIFEST" ]]; then
            echo "Gaming package manifest is missing." >&2
            exit 1
        fi
        mapfile -t gaming_packages < <(sed "s/#.*//; /^[[:space:]]*$/d" "$GAMING_MANIFEST")
        if [[ ${#gaming_packages[@]} -eq 0 ]]; then
            echo "Gaming package manifest is empty." >&2
            exit 1
        fi
        echo "Installing selected MOONUX gaming packages..."
        dnf --refresh -y install "${gaming_packages[@]}"
        ;;
    no)
        echo "Gaming packages skipped by user."
        ;;
    *)
        echo "Invalid MOONUX gaming choice: $choice" >&2
        exit 1
        ;;
esac

echo "MOONUX desktop installation completed."
