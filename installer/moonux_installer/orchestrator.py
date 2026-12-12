from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class InstallationStage:
    name: str
    action: Callable[[], object]


class InstallationError(RuntimeError):
    def __init__(self, stage: str, cause: Exception):
        self.stage = stage
        self.cause = cause
        super().__init__(f"Installation failed during: {stage}")


def run_installation(stages, on_progress=None):
    stages = list(stages)

    if not stages:
        raise ValueError("At least one installation stage is required.")

    names = [stage.name for stage in stages]

    if any(not name.strip() for name in names):
        raise ValueError("Installation stage names cannot be empty.")

    if len(names) != len(set(names)):
        raise ValueError("Installation stage names must be unique.")

    if any(not callable(stage.action) for stage in stages):
        raise ValueError("Every installation stage needs an action.")

    total = len(stages)
    completed = 0
    results = []

    for stage in stages:
        if on_progress:
            on_progress({
                "event": "started",
                "stage": stage.name,
                "completed": completed,
                "total": total,
                "percent": round(completed / total * 100),
            })

        try:
            result = stage.action()
        except Exception as exc:
            if on_progress:
                on_progress({
                    "event": "failed",
                    "stage": stage.name,
                    "completed": completed,
                    "total": total,
                    "percent": round(completed / total * 100),
                })
            raise InstallationError(stage.name, exc) from exc

        results.append(result)
        completed += 1

        if on_progress:
            on_progress({
                "event": "completed",
                "stage": stage.name,
                "completed": completed,
                "total": total,
                "percent": round(completed / total * 100),
            })

    return {
        "success": True,
        "completed": completed,
        "total": total,
        "percent": 100,
        "results": results,
    }



def create_progress_adapter(callback):
    def report(event):
        if callback is not None:
            callback(
                event=event["event"],
                stage=event["stage"],
                completed=event["completed"],
                total=event["total"],
                percent=event["percent"],
            )
    return report

STAGE_LABELS = {
    "Validate installation preparation": "Checking installation settings",
    "Create user account": "Creating your account",
    "Configure installed system": "Configuring MOONUX OS",
    "Enable first-boot services": "Preparing your desktop",
}


def stage_label(name):
    return STAGE_LABELS.get(name, name)

def installation_succeeded(result):
    return (
        isinstance(result, dict)
        and result.get("success") is True
        and result.get("completed") == result.get("total")
        and result.get("percent") == 100
        and result.get("total", 0) > 0
    )

