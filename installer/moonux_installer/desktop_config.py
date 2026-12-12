from pathlib import Path
import os

from .target import validate_target

KEYBOARDS = {
    "English (QWERTY)": "us",
    "French (AZERTY)": "fr",
}


def configure_desktop(target, username, keyboard):
    root = validate_target(target)
    if not root.is_absolute() or root == Path("/"):
        raise ValueError("Unsafe installation target.")
    if not username or username in (".", "..") or "/" in username:
        raise ValueError("Invalid target username.")
    if keyboard not in KEYBOARDS:
        raise ValueError("Unsupported keyboard layout.")

    home = root / "home" / username
    config_dir = home / ".config" / "hypr"
    main_config = config_dir / "hyprland.conf"
    moonux_config = config_dir / "moonux.conf"

    if not home.is_dir():
        raise ValueError("User home directory does not exist.")
    if home.is_symlink() or config_dir.is_symlink():
        raise ValueError("Refusing to configure a symlinked home path.")

    config_dir.mkdir(parents=True, exist_ok=True)

    defaults = f"""# MOONUX OS desktop defaults
input {{
    kb_layout = {KEYBOARDS[keyboard]}
}}
general {{
    gaps_in = 5
    gaps_out = 10
    border_size = 2
}}
decoration {{
    rounding = 8
    blur {{
        enabled = true
        size = 6
        passes = 2
    }}
}}
animations {{
    enabled = true
}}
exec-once = quickshell
"""

    moonux_config.write_text(defaults, encoding="utf-8")

    source_line = "source = ~/.config/hypr/moonux.conf"
    if main_config.exists():
        existing = main_config.read_text(encoding="utf-8")
        if source_line not in existing.splitlines():
            with main_config.open("a", encoding="utf-8") as config:
                config.write("\n" + source_line + "\n")
    else:
        main_config.write_text(source_line + "\n", encoding="utf-8")

    passwd = root / "etc/passwd"
    entry = next((line.split(":") for line in passwd.read_text(encoding="utf-8").splitlines() if line.split(":")[0] == username), None)
    if entry is None or len(entry) < 4 or not entry[2].isdigit() or not entry[3].isdigit():
        raise ValueError("Target user account is missing or invalid.")
    if os.geteuid() == 0:
        uid, gid = int(entry[2]), int(entry[3])
        for path in (home / ".config", config_dir, moonux_config, main_config):
            os.chown(path, uid, gid)

    return {
        "desktop": "Hyprland",
        "shell": "Quickshell",
        "keyboard": KEYBOARDS[keyboard],
        "configured": True,
    }
