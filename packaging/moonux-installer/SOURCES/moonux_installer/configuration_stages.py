from .orchestrator import InstallationStage
from .target_configuration import configure_installed_system
from .target import validate_target


def build_configuration_stages(target, username, language, keyboard, timezone):
    target = validate_target(target)
    return [
        InstallationStage(
            "Configure installed system",
            lambda: configure_installed_system(target, username, language, keyboard, timezone),
        )
    ]


def build_configuration_stages_from_answers(target, username, answers):
    required = ("Language", "Keyboard", "Time zone")
    missing = [key for key in required if not answers.get(key)]
    if missing:
        raise ValueError("Missing installation settings: " + ", ".join(missing))
    return build_configuration_stages(
        target, username,
        answers["Language"], answers["Keyboard"], answers["Time zone"],
    )
