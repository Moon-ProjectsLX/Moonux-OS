from pathlib import Path
import os
from .target import validate_target


SERVICES = (
    "NetworkManager.service",
    "bluetooth.service",
    "firewalld.service",
)
DESKTOP_SERVICE = "sddm.service"


def _enable_service(root, service, target_name):
    unit = root / "usr/lib/systemd/system" / service
    if not unit.is_file():
        raise FileNotFoundError(f"Missing installed service: {service}")
    wants = root / "etc/systemd/system" / f"{target_name}.wants"
    wants.mkdir(parents=True, exist_ok=True)
    link = wants / service
    expected = Path(os.path.relpath(unit, wants))
    if link.is_symlink() and link.readlink() == expected:
        return
    if link.exists() or link.is_symlink():
        raise FileExistsError(f"Conflicting service link: {link}")
    link.symlink_to(expected)


def enable_first_boot_services(target):
    root = validate_target(target)
    if root == Path("/"):
        raise ValueError("A separate installation target is required.")
    for service in SERVICES:
        _enable_service(root, service, "multi-user.target")
    _enable_service(root, DESKTOP_SERVICE, "graphical.target")
    default_target = root / "etc/systemd/system/default.target"
    expected = Path(os.path.relpath(root / "usr/lib/systemd/system/graphical.target", default_target.parent))
    if default_target.is_symlink() and default_target.readlink() == expected:
        pass
    elif default_target.exists() or default_target.is_symlink():
        raise FileExistsError(f"Conflicting default target: {default_target}")
    else:
        default_target.parent.mkdir(parents=True, exist_ok=True)
        default_target.symlink_to(expected)
    return {"enabled_services": [*SERVICES, DESKTOP_SERVICE], "default_target": "graphical.target"}
