from .orchestrator import InstallationStage, run_installation, create_progress_adapter
from .preparation import prepare_installation, build_preparation_report


def _prepare_with_report(answers, boot_mode):
    prepared = prepare_installation(answers, boot_mode=boot_mode)
    return {"prepared": prepared, "report": build_preparation_report(prepared)}


def build_preparation_stages(answers, boot_mode="uefi"):
    return [
        InstallationStage(
            "Validate installation preparation",
            lambda: _prepare_with_report(answers, boot_mode),
        )
    ]


def run_preparation(answers, boot_mode="uefi", on_progress=None):
    stages = build_preparation_stages(answers, boot_mode=boot_mode)
    return run_installation(
        stages,
        on_progress=create_progress_adapter(on_progress),
    )
