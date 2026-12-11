from textual.app import App, ComposeResult
from textual.message import Message
from textual.containers import Vertical
from textual.widgets import Static, Footer
from .hardware import detect_gpus
from .storage import list_disks
from .accounts import validate_account

class InstallationFailure(Message):
    def __init__(self, stage, error):
        super().__init__()
        self.stage = stage
        self.error = str(error)


class InstallationProgress(Message):
    def __init__(self, event, stage, completed, total, percent):
        super().__init__()
        self.event = event
        self.stage = stage
        self.completed = completed
        self.total = total
        self.percent = percent


STEPS = [
    ("", '[bold #B58AFF]Welcome and thank you for choosing MOONUX OS[/]\n\nA Fedora-based operating system, designed and ready for everything you want to have without needing to troubleshoot anything <3.\n\nStill in beta, so expect bugs and new updates soon.', ["Begin setup", "Exit"]),
    ("Language", "Choose your installation language.", ["English (US)", "English (UK)", "French", "Arabic", "Spanish", "German", "Portuguese (Brazil)", "Portuguese (Portugal)", "Italian", "Dutch", "Russian", "Turkish", "Polish", "Ukrainian", "Japanese", "Korean", "Chinese Simplified", "Chinese Traditional", "Hindi", "Swedish"]),
    ("Keyboard", "Choose your keyboard layout.", ["English (US)", "French (AZERTY)", "Arabic (101)"]),
    ("Time zone", "Choose your time zone.", ["Africa/Tunis", "Europe/Paris", "UTC"]),
    ("Desktop experience", "More options soon.", ["Default MOONUX Desktop (Hyprland + Ryoku)"]),
    ("Gaming setup", "Recommended if you want fewer setup problems when you start playing your games. These packages help prepare the system for gaming, but game compatibility can still vary. :)", ["Yes - install gaming packages", "No - skip gaming packages"]),
    ("Disk setup", "The 0.1 beta supports a clean-disk installation plan only. Install-alongside is planned for a future release.", ["Erase entire disk"]),
    ("User account", "Enter the account details for your MOONUX installation.", ["Continue"]),
]

EDITABLE_STEPS = [1, 2, 3, 4, 5, 6, 7]

class MoonuxInstaller(App):
    TITLE = "MOONUX Installer"
    CSS = """
    Screen { background: #101018; color: #eeeeF5; }
    #brand { height: 3; border: round #9670ff; color: #c4aaff; text-style: bold; content-align: center middle; margin: 1 2; }
    #heading { height: 3; color: #c4aaff; text-style: bold; content-align: center middle; }
    #description { height: auto; min-height: 5; margin: 1 4; content-align: center middle; }
    #options { height: 1fr; margin: 1 4; }
    #options Static { height: auto; margin: 1 0; padding: 0 2; }
    #hint { height: 2; color: #aaa5bb; content-align: center middle; }
    """
    BINDINGS = [("escape", "back", "Back"), ("ctrl+q", "quit", "Quit")]

    def __init__(self):
        super().__init__()
        self.installation_stage = "Preparing installation"
        self.installation_completed = 0
        self.installation_total = 0
        self.installation_percent = 0
        self.installation_success = False
        self.installation_error = ""
        self.readiness_report = None
        self.readiness_error = ""
        self.step = 0
        self.answers = {}
        self.original_answers = {}
        self.editing_step = None
        self.mode = "normal"
        self.current_options = []
        self.selected_option = 1
        self.disk_choices = []
        self.selected_disk = None
        self.account_username = ""
        self.account_password = ""
        self.account_confirmation = ""
        self.account_error = ""

    def compose(self) -> ComposeResult:
        yield Static("MOONUX OS 0.1 (beta) | Moon-ProjectsLX", id="brand")
        yield Static("", id="heading")
        yield Static("", id="description")
        yield Vertical(id="options")
        yield Static("↑ / ↓ = Move | Enter = Select | Number keys = Select | Esc = Back | Ctrl+Q = Quit | Type to enter text", id="hint")
        yield Footer()

    def installation_progress_callback(self, *, event, stage, completed, total, percent):
        self.call_from_thread(
            self.post_message,
            InstallationProgress(event, stage, completed, total, percent),
        )

    async def on_installation_failure(self, message: InstallationFailure):
        await self.show_installation_failure(message.stage, message.error)

    def installation_failure_callback(self, *, stage, error):
        self.call_from_thread(
            self.post_message,
            InstallationFailure(stage, error),
        )

    async def on_installation_progress(self, message: InstallationProgress):
        await self.update_installation_progress(
            message.stage, message.completed, message.total, message.percent
        )

    def reset_installation_state(self):
        self.installation_stage = "Preparing installation"
        self.installation_completed = 0
        self.installation_total = 0
        self.installation_percent = 0
        self.installation_success = False
        self.installation_error = ""
        self.readiness_report = None
        self.readiness_error = ""

    async def show_installation_failure(self, stage, error):
        self.installation_success = False
        self.installation_error = f"The installer encountered a problem during: {stage}."
        self.mode = "failure"
        await self.refresh_page()

    async def update_installation_progress(self, stage, completed, total, percent):
        from .orchestrator import stage_label
        self.set_installation_progress(f"Step {completed + 1} of {total}: {stage_label(stage)}", completed, total, percent)
        self.mode = "install_progress"
        await self.refresh_page()

    def mark_installation_success(self):
        self.installation_success = True
        self.installation_error = ""
        self.mode = "success"

    async def show_installation_success(self, result):
        from .orchestrator import installation_succeeded
        if not installation_succeeded(result):
            raise RuntimeError("Installation has not completed successfully")
        self.mark_installation_success()
        await self.refresh_page()

    async def on_mount(self) -> None:
        await self.refresh_page()

    async def refresh_page(self) -> None:
        container = self.query_one("#options", Vertical)
        await container.remove_children()

        if self.mode in (
            "username_input", "password_input", "confirm_password_input"
        ):
            prompts = {
                "username_input": ("Account details", "Enter your username:"),
                "password_input": ("Account details", "Enter a password (minimum 12 characters):"),
                "confirm_password_input": ("Confirm password", "Enter your password again:"),
            }
            title, prompt = prompts[self.mode]
            value = (
                self.account_username if self.mode == "username_input"
                else "*" * len(self.account_confirmation)
                if self.mode == "confirm_password_input"
                else "*" * len(self.account_password)
            )
            description = prompt + "\n\n" + value
            if self.account_error:
                description += "\n\n" + self.account_error
            options = []

        elif self.mode == "disk_select":
            self.disk_choices = [d for d in list_disks() if d["eligible"]]
            title = "Select installation disk"
            description = "Choose the disk for MOONUX OS. Only eligible disks are listed."
            options = [
                "{} — {} GB — {}".format(
                    d["path"],
                    round(d["size"] / 1000000000, 1),
                    d.get("model") or "Unknown model"
                )
                for d in self.disk_choices
            ] or ["Refresh disk list", "Back"]

        elif self.mode == "disk_confirm":
            d = self.selected_disk
            title = "Confirm installation disk"
            description = (
                "Disk: {}\nModel: {}\nCapacity: {} GB\n\n"
                "This records your installation choice only. This preview "
                "does not partition, format, or erase the disk."
            ).format(
                d["path"],
                d.get("model") or "Unknown model",
                round(d["size"] / 1000000000, 1)
            )
            options = ["Select this disk", "Choose another disk"]

        elif self.mode == "summary":
            title = "Summary"
            description = "Review your MOONUX OS installation settings.

"
            rows = []
            for index in range(1, len(STEPS)):
                name = STEPS[index][0]
                value = "Selected" if name == "Installation disk" and self.answers.get(name) else self.answers.get(name, "(not selected)")
                old = self.original_answers.get(name)
                suffix = f' [changed from {old}]' if old is not None and old != value else ""
                rows.append(f"{name}: {value}{suffix}")
            description += "\n".join(rows)
            options = ["Validate installation settings", "Exit installer", "Change selections"]
        elif self.mode == "readiness":
            title = "MOONUX OS readiness check"
            if self.readiness_report:
                report = self.readiness_report
                description = (
                    "Settings and package plan validated successfully." + chr(10)*2
                    + "Boot mode: {}".format(report["boot_mode"].upper()) + chr(10)
                    + "Total packages planned: {}".format(report["package_count"]) + chr(10)
                    + "Gaming: {}".format(report["gaming"]) + chr(10)*2
                    + "Execution: " + report.get("execution_status", "Validation only") + chr(10) + "Validation only — no installation performed." + chr(10)*2
                    + "Disk status: Unchanged" + chr(10) + "MOONUX OS has not been installed."
                )
            else:
                description = self.readiness_error + chr(10)*2 + "No installation was started."
            options = ["Return to installation summary"]
        elif self.mode == "install_progress":
            title = "Installing MOONUX OS"
            percent = self.installation_percent if self.installation_total else 0
            filled = round(percent / 5)
            bar = "█" * filled + "░" * (20 - filled)
            description = (
                f"{self.installation_stage}

"
                f"[{bar}] {percent}%

"
                f"{self.installation_completed} of {self.installation_total} stages completed.

"
                "This might take a while, so relax, grab something to eat, idk go live ur life"
            )
            options = []
        elif self.mode == "failure":
            title = "Installation failed"
            description = (
                "MOONUX OS could not finish installing.

"
                f"Details: {self.installation_error}

"
                "No successful installation is being reported."
            )
            options = ["Return to setup", "Exit installer"]
        elif self.mode == "success" and self.installation_success:
            title = "Installation complete"
            description = "Done! Restart your PC and enjoy :)

Press R or Enter to restart."
            options = []
        elif self.mode == "edit_menu":
            title = "What would you like to change?"
            description = "Choose a section to return to. Your other selections will be kept."
            options = [STEPS[index][0] for index in EDITABLE_STEPS]
        else:
            if self.step == 7:
                self.account_error = ""
                self.mode = "username_input"
                await self.refresh_page()
                return

            title, description, options = STEPS[self.step]

            if self.step == 4:
                gpus = detect_gpus()
                if gpus:
                    gpu_lines = [
                        "{} GPU ({})".format(
                            gpu["vendor"], gpu["pci_address"]
                        )
                        for gpu in gpus
                    ]
                    description += (
                        "\n\nDetected graphics hardware:\n"
                        + "\n".join(gpu_lines)
                    )
                else:
                    description += (
                        "\n\nNo supported graphics hardware detected."
                    )

            if self.step == 6:
                disks = [disk for disk in list_disks() if disk["eligible"]]
                if disks:
                    disk_lines = [
                        "{} — {} GB — {}".format(
                            disk["path"],
                            round(disk["size"] / 1000000000, 1),
                            disk.get("model") or "Unknown model"
                        )
                        for disk in disks
                    ]
                    description += (
                        "\n\nAvailable installation disks:\n"
                        + "\n".join(disk_lines)
                    )
                else:
                    description += (
                        "\n\nNo eligible installation disks detected."
                    )

        self.query_one("#heading", Static).update(title)
        self.query_one("#description", Static).update(description)
        self.current_options = options
        self.selected_option = 1
        await container.mount(Static(self.render_options(), id="menu"))

    def render_options(self) -> str:
        return "\n".join(
            f"{'>' if number == self.selected_option else ' '} {number}. {option}"
            for number, option in enumerate(self.current_options, 1)
        )

    async def choose(self, number: int) -> None:
        if self.mode == "disk_select":
            if not self.disk_choices:
                if number == 1:
                    await self.refresh_page()
                elif number == 2:
                    if self.editing_step == 6:
                        self.mode = "edit_menu"
                    else:
                        self.mode = "normal"
                        self.step = 6
                    await self.refresh_page()
                return
            if number > len(self.disk_choices):
                return
            self.selected_disk = self.disk_choices[number - 1]
            self.mode = "disk_confirm"
            await self.refresh_page()
            return

        if self.mode == "disk_confirm":
            if number == 1:
                self.answers["Installation disk"] = self.selected_disk["path"]
                self.answers["Disk setup"] = "Erase entire disk"
                if self.editing_step == 6:
                    self.mode = "summary"
                    self.editing_step = None
                else:
                    self.mode = "normal"
                    self.step = 7
                await self.refresh_page()
            elif number == 2:
                self.mode = "disk_select"
                await self.refresh_page()
            return

        if self.mode == "failure":
            if number == 1:
                self.reset_installation_state()
                self.mode = "summary"
                await self.refresh_page()
            elif number == 2:
                self.exit()
            return

        if self.mode == "summary":
            if number == 1:
                from .install import run_safe_installation
                try:
                    result = run_safe_installation(self.answers)
                    self.readiness_report = result["results"][0]["report"]
                    self.readiness_error = ""
                except Exception:
                    self.readiness_report = None
                    self.readiness_error = "Please review your installation settings and try again."
                self.mode = "readiness"
                await self.refresh_page()
            elif number == 2:
                self.exit()
            elif number == 3:
                self.mode = "edit_menu"
                await self.refresh_page()
            return
        if self.mode == "readiness":
            self.mode = "summary"
            await self.refresh_page()
            return

        if self.mode == "edit_menu":
            if 1 <= number <= len(EDITABLE_STEPS):
                self.editing_step = EDITABLE_STEPS[number - 1]
                self.step = self.editing_step
                self.mode = "editing"
                await self.refresh_page()
            return

        title, description, options = STEPS[self.step]
        if not 1 <= number <= len(options):
            return
        selected = options[number - 1]

        if self.step == 0 and selected == "Exit":
            self.exit()
            return

        if self.step == 6:
            self.mode = "disk_select"
            await self.refresh_page()
            return

        if self.mode == "editing":
            old_value = self.answers.get(title)
            if old_value != selected and old_value is not None:
                self.original_answers.setdefault(title, old_value)
            self.answers[title] = selected
            self.mode = "summary"
            self.editing_step = None
            await self.refresh_page()
            return

        if self.step == 0:
            self.step = 1
            await self.refresh_page()
            return

        self.answers[title] = selected
        if self.step == len(STEPS) - 1:
            self.mode = "summary"
        else:
            self.step += 1
        await self.refresh_page()

    async def on_key(self, event) -> None:
        if self.mode == "success" and self.installation_success:
            if event.key in ("r", "enter"):
                event.stop()
                self.notify("Restart will be enabled after the real installation workflow is connected.")
            return

        if self.mode in (
            "username_input", "password_input", "confirm_password_input"
        ):
            if event.key == "enter":
                event.stop()
                if self.mode == "username_input":
                    if not self.account_username:
                        self.account_error = "Username cannot be empty."
                    else:
                        self.account_error = ""
                        self.mode = "password_input"

                elif self.mode == "password_input":
                    if len(self.account_password) < 12:
                        self.account_error = "Password must contain at least 12 characters."
                    else:
                        self.account_error = ""
                        self.mode = "confirm_password_input"

                else:
                    if self.account_password != self.account_confirmation:
                        self.account_error = "Passwords do not match. Try again."
                    else:
                        try:
                            validate_account(
                                self.account_username,
                                self.account_password
                            )
                        except ValueError as exc:
                            self.account_error = str(exc)
                        else:
                            self.answers["User account"] = self.account_username
                            self.account_error = ""
                            self.editing_step = None
                            self.mode = "summary"

                await self.refresh_page()
                return

            if event.key == "backspace":
                event.stop()
                if self.mode == "username_input":
                    self.account_username = self.account_username[:-1]
                elif self.mode == "password_input":
                    self.account_password = self.account_password[:-1]
                else:
                    self.account_confirmation = self.account_confirmation[:-1]
                await self.refresh_page()
                return

            char = event.character
            if char and char.isprintable():
                event.stop()
                if self.mode == "username_input" and len(self.account_username) < 32:
                    self.account_username += char
                elif self.mode == "password_input" and len(self.account_password) < 256:
                    self.account_password += char
                elif self.mode == "confirm_password_input" and len(self.account_confirmation) < 256:
                    self.account_confirmation += char
                await self.refresh_page()
            return

        if event.key == "up":
            event.stop()
            self.selected_option = (self.selected_option - 2) % len(self.current_options) + 1
        elif event.key == "down":
            event.stop()
            self.selected_option = self.selected_option % len(self.current_options) + 1
        elif event.key == "enter":
            event.stop()
            await self.choose(self.selected_option)
            return
        elif event.key.isdigit() and event.key != "0":
            event.stop()
            await self.choose(int(event.key))
            return
        else:
            return
        self.query_one("#menu", Static).update(self.render_options())

    async def action_back(self) -> None:
        if self.mode == "confirm_password_input":
            self.account_confirmation = ""
            self.mode = "password_input"
        elif self.mode == "password_input":
            self.account_password = ""
            self.account_confirmation = ""
            self.mode = "username_input"
        elif self.mode == "username_input":
            self.account_username = ""
            self.account_password = ""
            self.account_confirmation = ""
            if self.editing_step == 7:
                self.mode = "edit_menu"
                self.editing_step = None
            else:
                self.mode = "normal"
                self.step = 6
        elif self.mode == "disk_confirm":
            self.mode = "disk_select"
        elif self.mode == "disk_select":
            if self.editing_step == 6:
                self.mode = "edit_menu"
            else:
                self.mode = "normal"
                self.step = 6
        elif self.mode == "summary":
            self.mode = "normal"
            self.step = len(STEPS) - 1
        elif self.mode == "edit_menu":
            self.mode = "summary"
        elif self.mode == "editing":
            self.mode = "edit_menu"
            self.editing_step = None
        elif self.step > 0:
            self.step -= 1
        await self.refresh_page()


if __name__ == "__main__":
    MoonuxInstaller().run()
