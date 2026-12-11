    from pathlib import Path

    KEYBOARDS = {
        "English (US)": "us",
        "French (AZERTY)": "fr",
        "Arabic (101)": "ara",
    }


    def configure_desktop(target, username, keyboard):
        root = Path(target)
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

        defaults = (
            "# MOONUX OS desktop defaults
"
            "input {
"
            f"    kb_layout = {KEYBOARDS[keyboard]}
"
            "}
"
            "general {
"
            "    gaps_in = 5
"
            "    gaps_out = 10
"
            "    border_size = 2
"
            "}
"
            "decoration {
"
            "    rounding = 8
"
            "    blur {
"
            "        enabled = true
"
            "        size = 6
"
            "        passes = 2
"
            "    }
"
            "}
"
            "animations {
"
            "    enabled = true
"
            "}
"
            "exec-once = quickshell
"
        )

        moonux_config.write_text(defaults, encoding="utf-8")

        source_line = "source = ~/.config/hypr/moonux.conf"
        if main_config.exists():
            existing = main_config.read_text(encoding="utf-8")
            if source_line not in existing.splitlines():
                with main_config.open("a", encoding="utf-8") as config:
                    config.write("
" + source_line + "
")
        else:
            main_config.write_text(source_line + "
", encoding="utf-8")

        return {"desktop": "Hyprland", "shell": "Quickshell",
                "keyboard": KEYBOARDS[keyboard], "configured": True}
