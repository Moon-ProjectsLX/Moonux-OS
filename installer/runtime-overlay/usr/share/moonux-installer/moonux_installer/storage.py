import json
import subprocess
from pathlib import Path

MINIMUM_DISK_SIZE = 32 * 1000 ** 3
GIB = 1024 ** 3

def _read_devices():
    command = [
        "lsblk", "--json", "--bytes",
        "--output",
        "NAME,PATH,SIZE,MODEL,TYPE,TRAN,RM,RO,FSTYPE,MOUNTPOINTS,PKNAME,PARTTYPE"
    ]
    result = subprocess.run(
        command, check=True, capture_output=True, text=True
    )
    return json.loads(result.stdout).get("blockdevices", [])

def _walk(device):
    yield device
    for child in device.get("children") or []:
        yield from _walk(child)

def list_disks():
    devices = _read_devices()
    disks = []
    excluded = ("zram", "loop", "ram", "fd")

    for disk in devices:
        if disk.get("type") != "disk":
            continue
        if disk.get("name", "").startswith(excluded):
            continue

        reasons = []
        if disk.get("rm"):
            reasons.append("Removable disk")

        if disk.get("ro"):
            reasons.append("Read-only disk")

        if disk.get("size", 0) < MINIMUM_DISK_SIZE:
            reasons.append("Disk is smaller than 32 GB")

        mounts = []
        has_swap = False
        for item in _walk(disk):
            mounts.extend(item.get("mountpoints") or [])
            if (item.get("fstype") or "").lower() == "swap":
                has_swap = True

        mounts = sorted(set(m for m in mounts if m))
        if mounts:
            reasons.append("Contains mounted filesystems")
        if has_swap:
            reasons.append("Contains a swap partition")

        entry = dict(disk)
        entry["mountpoints_found"] = mounts
        entry["eligible"] = not reasons
        entry["reasons"] = reasons
        disks.append(entry)

    return disks

def get_installation_plan(disk_path, boot_mode=None):
    disks = list_disks()
    disk = next(
        (item for item in disks if item.get("path") == disk_path),
        None
    )

    if disk is None:
        raise ValueError("Selected disk was not found.")

    if not disk["eligible"]:
        raise ValueError(
            "Disk is not eligible: " + "; ".join(disk["reasons"])
        )

    if boot_mode is None:
        boot_mode = (
            "uefi" if Path("/sys/firmware/efi").is_dir() else "bios"
        )

    if boot_mode not in ("uefi", "bios"):
        raise ValueError("Unsupported boot mode.")

    total = disk["size"]

    if boot_mode == "uefi":
        partitions = [
            {
                "number": 1,
                "name": "MOONUX EFI",
                "size_bytes": GIB,
                "filesystem": "FAT32",
                "mountpoint": "/boot/efi",
                "type": "EFI System Partition",
            },
            {
                "number": 2,
                "name": "MOONUX ROOT",
                "size_bytes": total - GIB,
                "filesystem": "Btrfs",
                "mountpoint": "/",
                "type": "Linux filesystem",
            },
        ]
    else:
        partitions = [
            {
                "number": 1,
                "name": "MOONUX BIOS",
                "size_bytes": 2 * 1024 ** 2,
                "filesystem": None,
                "mountpoint": None,
                "type": "BIOS boot partition",
            },
            {
                "number": 2,
                "name": "MOONUX ROOT",
                "size_bytes": total - 2 * 1024 ** 2,
                "filesystem": "Btrfs",
                "mountpoint": "/",
                "type": "Linux filesystem",
            },
        ]

    return {
        "disk": disk["path"],
        "model": disk.get("model") or "Unknown model",
        "size_bytes": total,
        "boot_mode": boot_mode,
        "partition_table": "GPT",
        "partitions": partitions,
        "destructive": True,
        "executed": False,
    }
