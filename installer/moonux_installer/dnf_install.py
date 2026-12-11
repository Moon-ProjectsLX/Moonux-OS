from pathlib import Path
import shlex

FEDORA_RELEASE = "45"

def create_dnf_command(plan, target_root, dnf5="/usr/bin/dnf5"):
    target = Path(target_root)

    if not target.is_absolute() or target == Path("/"):
        raise ValueError("Unsafe installation target.")

    if plan.get("executed") is not False or plan.get("dry_run") is not True:
        raise ValueError("Only a dry-run package plan is accepted.")

    if plan.get("boot_mode") not in ("uefi", "bios"):
        raise ValueError("Invalid boot mode.")

    packages = plan.get("packages")
    if not isinstance(packages, list) or not packages:
        raise ValueError("Package plan is empty.")

    if len(packages) != len(set(packages)):
        raise ValueError("Package plan contains duplicates.")

    command = [
        dnf5,
        "--installroot=" + str(target),
        "--releasever=" + FEDORA_RELEASE,
        "--setopt=reposdir=" + str(target / "etc/yum.repos.d"),
        "--setopt=install_weak_deps=True",
        "--assumeyes",
        "--setopt=tsflags=test",
        "install",
        "@core",
        *packages,
    ]

    return {
        "command": command,
        "display": shlex.join(command),
        "target": str(target),
        "releasever": FEDORA_RELEASE,
        "dry_run": True,
        "executed": False,
    }
