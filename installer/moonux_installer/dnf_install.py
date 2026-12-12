from pathlib import Path
from .target import validate_target
import re
import shlex
import subprocess

FEDORA_RELEASE = "45"
TEST_ROOT = Path("/var/tmp/moonux-install-tests")


def _validate_plan(plan):
    if plan.get("executed") is not False or plan.get("dry_run") is not True:
        raise ValueError("Invalid package plan.")

    if plan.get("boot_mode") not in ("uefi", "bios"):
        raise ValueError("Invalid boot mode.")

    packages = plan.get("packages")
    if not isinstance(packages, list) or not packages:
        raise ValueError("Package plan is empty.")

    if len(packages) != len(set(packages)):
        raise ValueError("Package plan contains duplicates.")

    for package in packages:
        if not isinstance(package, str) or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9._+:-]*", package
        ):
            raise ValueError(f"Invalid package name: {package}")

    return packages


def create_dnf_command(plan, target_root, dnf5="/usr/bin/dnf5"):
    target = Path(target_root)

    if not target.is_absolute() or target == Path("/"):
        raise ValueError("Unsafe installation target.")

    packages = _validate_plan(plan)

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


def execute_dnf_test_install(plan, target_name, dnf5="/usr/bin/dnf5"):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", target_name):
        raise ValueError("Invalid test target name.")

    packages = _validate_plan(plan)

    root = TEST_ROOT.resolve()
    root.mkdir(parents=True, exist_ok=True)
    target = validate_target(root / target_name)
    target.mkdir(parents=True, exist_ok=True)

    project_root = Path(__file__).resolve().parents[2]
    repository_files = {
        "build/repositories/ryoku.repo": "etc/yum.repos.d/ryoku.repo",
        "build/repositories/hyprland-copr.repo": "etc/yum.repos.d/hyprland-copr.repo",
"build/repositories/fedora.repo": "etc/yum.repos.d/fedora.repo",
"build/repositories/fedora-updates.repo": "etc/yum.repos.d/fedora-updates.repo",
"build/repositories/fedora-cisco-openh264.repo": "etc/yum.repos.d/fedora-cisco-openh264.repo",
"build/iso-overlay/moonux/keys/RPM-GPG-KEY-fedora-45-primary": "usr/share/pki/rpm-gpg/RPM-GPG-KEY-fedora-45-primary",
        "build/iso-overlay/moonux/keys/RPM-GPG-KEY-ryoku": "etc/pki/rpm-gpg/RPM-GPG-KEY-ryoku",
        "build/iso-overlay/moonux/keys/RPM-GPG-KEY-sdegler-hyprland": "etc/pki/rpm-gpg/RPM-GPG-KEY-sdegler-hyprland",
    }

    for source, destination in repository_files.items():
        source_path = project_root / source
        if not source_path.is_file():
            raise FileNotFoundError(f"Missing repository asset: {source}")
        destination_path = target / destination
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        destination_path.write_bytes(source_path.read_bytes())

    command = [
        dnf5,
        "--installroot=" + str(target),
        "--releasever=" + FEDORA_RELEASE,
        "--setopt=reposdir=" + str(target / "etc/yum.repos.d"),
        "--setopt=install_weak_deps=True",
        "--assumeyes",
        "install",
        "@core",
        *packages,
    ]

    subprocess.run(command, check=True)

    return {
        "target": str(target),
        "dry_run": False,
        "executed": True,
    }
