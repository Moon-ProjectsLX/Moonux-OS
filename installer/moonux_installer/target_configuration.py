from .system_config import configure_target
from .desktop_config import configure_desktop


def configure_installed_system(target, username, language, keyboard, timezone):
    system = configure_target(target, language, keyboard, timezone)
    desktop = configure_desktop(target, username, keyboard)
    return {
        "system": system,
        "desktop": desktop,
        "configured": True,
    }
