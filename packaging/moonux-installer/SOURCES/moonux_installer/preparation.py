from dataclasses import dataclass
from types import MappingProxyType
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from .package_plan import create_package_plan
from .system_config import LANGUAGES, KEYBOARDS
from .accounts import validate_account


@dataclass(frozen=True)
class InstallationPreparation:
    answers: dict
    package_plan: object

    @property
    def packages(self):
        return tuple(self.package_plan["packages"])

    @property
    def package_count(self):
        return len(self.packages)

    @property
    def dry_run(self):
        return self.package_plan["dry_run"]

    @property
    def executed(self):
        return self.package_plan["executed"]

    @property
    def status(self):
        return "Preparation preview only" if self.dry_run and not self.executed else "Invalid preparation state"

    @property
    def summary(self):
        return {
            "status": self.status,
            "boot_mode": self.package_plan["boot_mode"],
            "disk_selected": bool(self.answers.get("Installation disk")),
            "language": self.answers["Language"],
            "keyboard": self.answers["Keyboard"],
            "timezone": self.answers["Time zone"],
            "desktop": self.answers["Desktop"],
            "gaming": self.answers["Gaming"],
            "gaming_packages_enabled": self.answers["Gaming"] == "Yes",
            "package_count": self.package_count,
            "dry_run": self.dry_run,
            "executed": self.executed,
        }


def prepare_installation(answers, boot_mode="uefi"):
    required = ("Language", "Keyboard", "Time zone", "User account", "Installation disk", "Disk setup", "Desktop", "Gaming")
    missing = [key for key in required if not answers.get(key)]
    if missing:
        raise ValueError("Missing setup answers: " + ", ".join(missing))
    validate_account(answers["User account"], "Temporary-Preview-Only-Password")
    if answers["Language"] not in LANGUAGES:
        raise ValueError("Unsupported language selection")
    if answers["Keyboard"] not in KEYBOARDS:
        raise ValueError("Unsupported keyboard selection")
    if not isinstance(answers["Time zone"], str) or "/" not in answers["Time zone"]:
        raise ValueError("Invalid time zone selection")
    try:
        ZoneInfo(answers["Time zone"])
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Unknown time zone selection") from None
    if answers["Disk setup"] != "Erase entire disk":
        raise ValueError("Unsupported beta disk setup choice")
    if answers["Desktop"] != "Default MOONUX Desktop (Hyprland + Ryoku)":
        raise ValueError("Unsupported desktop choice")
    if answers["Gaming"] not in ("Yes", "No"):
        raise ValueError("Gaming choice must be Yes or No")
    plan = create_package_plan(boot_mode=boot_mode, gaming="yes" if answers["Gaming"] == "Yes" else "no")
    plan = dict(plan)
    plan["packages"] = tuple(plan["packages"])
    plan["groups"] = tuple(plan["groups"])
    plan = MappingProxyType(plan)
    if plan.get("dry_run") is not True or plan.get("executed") is not False:
        raise RuntimeError("Preparation only accepts non-executed package plans")
    return InstallationPreparation(answers=MappingProxyType(dict(answers)), package_plan=plan)

def build_preparation_report(prepared):
    return {
        "status": "Settings validated" if prepared.status else "Needs attention",
        "disk_selected": bool(prepared.answers.get("Installation disk")),
        "boot_mode": prepared.package_plan["boot_mode"],
        "desktop": prepared.answers["Desktop"],
        "gaming": prepared.answers["Gaming"],
        "package_count": prepared.package_count,
        "dry_run": prepared.dry_run,
        "executed": prepared.executed,
        "installation_completed": False,
        "validation_only": True,
        "execution_status": "Validation only; no packages installed" if prepared.dry_run else "Executed",
    }

