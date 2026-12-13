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
        "version": "0.7 (beta)",
        "disk_plan": plan,
        "btrfs_subvolumes": btrfs_layout(),
        "target": str(target_path),
        "stages": STAGES.copy(),
        "dry_run": True,
        "executed": False,
    }


from .configuration_stages import build_configuration_stages_from_answers
from .first_boot import enable_first_boot_services
from .accounts import create_account
from .orchestrator import InstallationStage


def build_post_installation_stages(target, username, password, language, keyboard, timezone):
    target = validate_target(target)
    return [
        InstallationStage(
            "Create user account",
            lambda: create_account(target, username, password),
        ),
        *build_configuration_stages_from_answers(target, username, {"Language": language, "Keyboard": keyboard, "Time zone": timezone}),
        InstallationStage(
            "Enable first-boot services",
            lambda: enable_first_boot_services(target),
        ),
    ]


from .orchestrator import run_installation, create_progress_adapter


def run_post_installation(target, username, password, language, keyboard, timezone, on_progress=None):
    stages = build_post_installation_stages(
        target, username, password, language, keyboard, timezone
    )
    return run_installation(stages, on_progress=create_progress_adapter(on_progress))


def build_post_installation_stages_from_answers(target, password, answers):
    required = ("User account", "Language", "Keyboard", "Time zone")
    missing = [key for key in required if not answers.get(key)]
    if missing:
        raise ValueError("Missing installation settings: " + ", ".join(missing))
    return build_post_installation_stages(
        target, answers["User account"], password,
        answers["Language"], answers["Keyboard"], answers["Time zone"],
    )


def run_post_installation_from_answers(target, password, answers, on_progress=None):
    stages = build_post_installation_stages_from_answers(target, password, answers)
    return run_installation(stages, on_progress=create_progress_adapter(on_progress))


def run_installation_preparation(answers, boot_mode="uefi", on_progress=None):
    from .preparation_stages import run_preparation
    return run_preparation(answers, boot_mode=boot_mode, on_progress=on_progress)

def build_safe_installation_stages(answers, boot_mode="uefi"):
    """Build non-destructive stages for reviewing installation readiness."""
    from .preparation_stages import build_preparation_stages
    return build_preparation_stages(answers, boot_mode=boot_mode)

def run_safe_installation(answers, boot_mode="uefi", on_progress=None):
    from .orchestrator import run_installation, create_progress_adapter
    stages = build_safe_installation_stages(answers, boot_mode=boot_mode)
    return run_installation(stages, on_progress=create_progress_adapter(on_progress))


# Isolated test installation workflow. Never partitions or formats disks.
import re
from .dnf_install import TEST_ROOT, execute_dnf_test_install
from .package_plan import create_package_plan


def build_test_installation_stages(
    target_name, boot_mode, gaming, username, password,
    language, keyboard, timezone
):
    if not isinstance(target_name, str) or not re.fullmatch(
        r"[A-Za-z0-9_-]{1,40}", target_name
    ):
        raise ValueError("Invalid test target name.")

    target = TEST_ROOT / target_name
    package_plan = create_package_plan(boot_mode, gaming)

    return [
        InstallationStage(
            "Install MOONUX base packages",
            lambda: execute_dnf_test_install(package_plan, target_name),
        ),
        *build_post_installation_stages(
            target, username, password, language, keyboard, timezone
        ),
    ]


def run_test_installation(
    target_name, boot_mode, gaming, username, password,
    language, keyboard, timezone, on_progress=None
):
    stages = build_test_installation_stages(
        target_name, boot_mode, gaming, username, password,
        language, keyboard, timezone
    )
    return run_installation(
        stages, on_progress=create_progress_adapter(on_progress)
    )
