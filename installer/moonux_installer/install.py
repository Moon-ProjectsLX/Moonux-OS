from .partition import prepare_partition_plan
from .filesystem import btrfs_layout
from .target import validate_target

STAGES = [
    "Validate installation",
    "Prepare partitions",
    "Create filesystems",
    "Install MOONUX base system",
    "Install desktop",
    "Configure user account",
    "Configure bootloader",
    "Verify installation",
]

def create_installation_preview(disk_path, target, boot_mode=None):
    plan = prepare_partition_plan(disk_path, boot_mode)
    target_path = validate_target(target)

    return {
        "distribution": "MOONUX OS",
        "version": "0.1 (beta)",
        "disk_plan": plan,
        "btrfs_subvolumes": btrfs_layout(),
        "target": str(target_path),
        "stages": STAGES.copy(),
        "dry_run": True,
        "executed": False,
    }
