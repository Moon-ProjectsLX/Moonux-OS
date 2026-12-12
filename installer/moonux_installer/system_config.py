from pathlib import Path
import os
import re

from .target import validate_target

LANGUAGES = {
    "English (US)": "en_US.UTF-8",
    "English (UK)": "en_GB.UTF-8",
    "French": "fr_FR.UTF-8",
    "Arabic": "ar_TN.UTF-8",
    "Spanish": "es_ES.UTF-8",
    "German": "de_DE.UTF-8",
    "Portuguese (Brazil)": "pt_BR.UTF-8",
    "Portuguese (Portugal)": "pt_PT.UTF-8",
    "Italian": "it_IT.UTF-8",
    "Dutch": "nl_NL.UTF-8",
    "Russian": "ru_RU.UTF-8",
    "Turkish": "tr_TR.UTF-8",
    "Polish": "pl_PL.UTF-8",
    "Ukrainian": "uk_UA.UTF-8",
    "Japanese": "ja_JP.UTF-8",
    "Korean": "ko_KR.UTF-8",
    "Chinese (Simplified)": "zh_CN.UTF-8",
    "Chinese (Traditional)": "zh_TW.UTF-8",
    "Hindi": "hi_IN.UTF-8",
    "Swedish": "sv_SE.UTF-8",
}

KEYBOARDS = {
    "English (QWERTY)": "us",
    "French (AZERTY)": "fr",
}


def available_timezones(target):
    root = Path(target)
    zoneinfo = root / "usr/share/zoneinfo"
    if not zoneinfo.is_dir():
        raise ValueError("Target system has no timezone database.")

    result = set()
    for table_name in ("zone1970.tab", "zone.tab"):
        table = zoneinfo / table_name
        if table.is_file():
            for line in table.read_text(encoding="utf-8").splitlines():
                if line and not line.startswith("#"):
                    fields = line.split("	")
                    if len(fields) >= 3:
                        result.add(fields[2])
            if result:
                break

    result.add("UTC")
    return sorted(result)


def detect_system_timezone():
    localtime = Path("/etc/localtime")
    try:
        resolved = localtime.resolve(strict=True)
        marker = "/usr/share/zoneinfo/"
        value = str(resolved)
        if marker in value:
            zone = value.split(marker, 1)[1]
            if zone and (Path("/usr/share/zoneinfo") / zone).is_file():
                return zone
    except OSError:
        pass

    timezone_file = Path("/etc/timezone")
    try:
        zone = timezone_file.read_text(encoding="utf-8").strip()
        if zone and (Path("/usr/share/zoneinfo") / zone).is_file():
            return zone
    except OSError:
        pass
    return "UTC"


def configure_target(target, language, keyboard, timezone):
    root = validate_target(target)
    if not root.is_absolute() or root == Path("/"):
        raise ValueError("Unsafe installation target.")
    if not root.is_dir():
        raise ValueError("Installation target does not exist.")
    if language not in LANGUAGES:
        raise ValueError("Unsupported language.")
    if keyboard not in KEYBOARDS:
        raise ValueError("Unsupported keyboard layout.")
    if not isinstance(timezone, str) or not re.fullmatch(
        r"[A-Za-z0-9_+./-]+", timezone
    ):
        raise ValueError("Invalid timezone name.")

    etc = root / "etc"
    zoneinfo = root / "usr/share/zoneinfo"
    zone = zoneinfo / timezone

    if not etc.is_dir() or not zone.is_file():
        raise ValueError("Timezone is not available in the target system.")

    resolved_zoneinfo = zoneinfo.resolve()
    resolved_zone = zone.resolve()
    if not resolved_zone.is_relative_to(resolved_zoneinfo):
        raise ValueError("Timezone path escapes the timezone database.")

    def replace_file(path, content):
        temporary = path.with_name(path.name + ".moonux-new")
        temporary.write_text(content, encoding="utf-8")
        os.replace(temporary, path)

    replace_file(
        etc / "locale.conf",
        f"LANG={LANGUAGES[language]}\n",
    )
    replace_file(
        etc / "vconsole.conf",
        f"KEYMAP={KEYBOARDS[keyboard]}\n",
    )

    temporary_link = etc / ".localtime-moonux"
    temporary_link.unlink(missing_ok=True)
    temporary_link.symlink_to(os.path.relpath(zone, etc))
    temporary_link.replace(etc / "localtime")

    return {
        "language": LANGUAGES[language],
        "keyboard": KEYBOARDS[keyboard],
        "timezone": timezone,
        "configured": True,
    }
