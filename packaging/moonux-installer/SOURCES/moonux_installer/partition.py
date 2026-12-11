from .storage import get_installation_plan

def prepare_partition_plan(disk_path, boot_mode=None):
    plan = get_installation_plan(disk_path, boot_mode)
    if not plan["partitions"]:
        raise ValueError("Partition plan is empty.")
    if sum(p["size_bytes"] for p in plan["partitions"]) != plan["size_bytes"]:
        raise ValueError("Partition sizes do not match disk capacity.")
    return plan
