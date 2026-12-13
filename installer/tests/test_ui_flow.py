import unittest
from unittest.mock import patch

from moonux_installer.app import MoonuxInstaller


class InstallerUIFlowTests(unittest.IsolatedAsyncioTestCase):
    async def test_setup_flow_reaches_preview_without_touching_disk(self):
        fake_disks = [{
            "path": "/dev/testdisk",
            "size": 64 * 1024 ** 3,
            "model": "Test Disk",
            "eligible": True,
            "reasons": [],
        }]
        with patch("moonux_installer.app.list_disks", return_value=fake_disks):
            app = MoonuxInstaller()
            async with app.run_test() as pilot:
                for _ in range(7):
                    await pilot.press("enter")
                await pilot.press("enter")  # choose the only test disk
                await pilot.press("enter")  # confirm selection, not erase
                for key in "moonux":
                    await pilot.press(key)
                await pilot.press("enter")
                for key in "secure-passphrase-2026":
                    await pilot.press(key)
                await pilot.press("enter")
                for key in "secure-passphrase-2026":
                    await pilot.press(key)
                await pilot.press("enter")

                self.assertEqual(app.mode, "summary")
                self.assertEqual(app.answers["Installation disk"], "/dev/testdisk")
                self.assertEqual(app.answers["User account"], "moonux")
                self.assertEqual(app.query_one("#heading").render().plain, "Summary")
                self.assertFalse(app.answers.get("Disk erased", False))

    async def test_q_and_zero_can_be_typed_in_username(self):
        app = MoonuxInstaller()
        app.step = 5
        async with app.run_test() as pilot:
            await pilot.press("q", "0")
            self.assertEqual(app.account_username, "q0")

    async def test_escape_leaves_account_entry(self):
        app = MoonuxInstaller()
        app.step = 5
        async with app.run_test() as pilot:
            await pilot.press("escape")
            self.assertEqual(app.mode, "normal")
            self.assertEqual(app.step, 4)


    async def test_readiness_mode_renders_report_and_returns_to_summary(self):
        app = MoonuxInstaller()
        app.mode = "readiness"
        app.readiness_report = {
            "status": "Settings validated",
            "disk_selected": True,
            "boot_mode": "UEFI",
            "desktop": "GNOME",
            "gaming": "Yes",
            "package_count": 42,
            "execution_status": "Validation only; no packages installed",
        }
        async with app.run_test() as pilot:
            await app.refresh_page()
            self.assertEqual(app.query_one("#heading").render().plain, "Installation readiness")
            self.assertIn("Settings validated", app.query_one("#description").render().plain)
            await pilot.press("enter")
            self.assertEqual(app.mode, "summary")
            self.assertEqual(app.query_one("#heading").render().plain, "Summary")


    async def test_summary_to_readiness_flow_populates_report_and_returns(self):
        from unittest.mock import patch

        fake_result = {
            "ok": True,
            "completed": 1,
            "total": 1,
            "percent": 100,
            "results": [{
                "report": {
                    "status": "Ready for installation",
                    "disk_selected": True,
                    "boot_mode": "UEFI",
                    "desktop": "Hyprland + Ryoku",
                    "gaming": "Yes",
                    "package_count": 55,
                    "execution_status": "Validation only",
                }
            }],
        }
        app = MoonuxInstaller()
        app.mode = "summary"
        with patch("moonux_installer.install.run_safe_installation", return_value=fake_result):
            async with app.run_test() as pilot:
                await app.refresh_page()
                self.assertEqual(app.query_one("#heading").render().plain, "Summary")
                await pilot.press("enter")
                await pilot.pause()
                self.assertEqual(app.mode, "readiness")
                self.assertEqual(app.query_one("#heading").render().plain, "Installation readiness")
                self.assertIn("Ready for installation", app.query_one("#description").render().plain)
                await pilot.press("enter")
                self.assertEqual(app.mode, "summary")
                self.assertEqual(app.query_one("#heading").render().plain, "Summary")


if __name__ == "__main__":
    unittest.main()
