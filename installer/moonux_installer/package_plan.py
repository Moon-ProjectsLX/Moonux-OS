import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_PACKAGE_DIR = Path(__file__).resolve().parent.parent / "packages"
SOURCE_PACKAGE_DIR = PROJECT_ROOT / "system" / "packages"
PACKAGE_DIR = RUNTIME_PACKAGE_DIR if RUNTIME_PACKAGE_DIR.is_dir() else SOURCE_PACKAGE_DIR

CORE_GROUPS = ["core"]

SYSTEM_PACKAGES = [
    "kernel",
    "kernel-core",
    "kernel-modules-core",
    "kernel-modules",
    "dracut",
    "dracut-config-generic",
    "systemd-udev",
    "filesystem",
    "setup",
    "dosfstools",
    "e2fsprogs",
    "cryptsetup",
]

BOOT_PACKAGES = {
    "uefi": [
        "grub2-efi-x64",
        "grub2-tools",
        "grub2-common",
        "shim-x64",
        "efibootmgr",
    ],
    "bios": [
        "grub2-pc",
        "grub2-tools",
        "grub2-common",
    ],
}

def read_manifest(path):
    packages = []
    for line in Path(path).read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            packages.append(line)
    return packages

def validate_packages(packages):
    for package in packages:
        if not re.fullmatch(r"[A-Za-z0-9_+.-]+", package):
            raise ValueError("Invalid package name: " + package)
    return list(dict.fromkeys(packages))

def create_package_plan(boot_mode, gaming="no"):
    if boot_mode not in BOOT_PACKAGES:
        raise ValueError("Boot mode must be uefi or bios.")
    if gaming not in ("yes", "no"):
        raise ValueError("Gaming choice must be yes or no.")

    base = read_manifest(PACKAGE_DIR / "base.txt")
    desktop = read_manifest(PACKAGE_DIR / "desktop.txt")
    optional_gaming = read_manifest(PACKAGE_DIR / "gaming.txt")

    packages = SYSTEM_PACKAGES + BOOT_PACKAGES[boot_mode] + base + desktop

    if gaming == "yes":
        packages += optional_gaming

    return {
        "distribution": "MOONUX OS",
        "version": "0.7 (beta)",
        "boot_mode": boot_mode,
        "groups": CORE_GROUPS.copy(),
        "packages": validate_packages(packages),
        "gaming": gaming,
        "dry_run": True,
        "executed": False,
    }
