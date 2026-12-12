from pathlib import Path

from .dnf_install import execute_dnf_test_install
from .orchestrator import InstallationStage
from .package_plan import create_package_plan
from .target import TEST_ROOT, validate_target


def build_test_installation_stages(answers, target_name, boot_mode="uefi"):
    if not isinstance(target_name, str) or not target_name or "/" in target_name or target_name in (".", ".."):
        raise ValueError("Invalid test target name.")

    gaming = answers.get("Gaming", "no")
    plan = create_package_plan(boot_mode, gaming)
    target = validate_target(TEST_ROOT / target_name)
    if target.parent != TEST_ROOT.resolve():
        raise ValueError("Test target must be a direct child of the test root.")

    return [InstallationStage(
        "Install test packages",
        lambda: execute_dnf_test_install(plan, target.name),
    )]


def build_test_configuration_stages(answers, target_name, username):
    from .configuration_stages import build_configuration_stages_from_answers

    if not isinstance(target_name, str) or not target_name or "/" in target_name or target_name in (".", ".."):
        raise ValueError("Invalid test target name.")

    target = validate_target(TEST_ROOT / target_name)
    if target.parent != TEST_ROOT.resolve():
        raise ValueError("Test target must be a direct child of the test root.")

    if not isinstance(username, str) or not username:
        raise ValueError("Invalid test username.")

    return build_configuration_stages_from_answers(target, username, answers)
