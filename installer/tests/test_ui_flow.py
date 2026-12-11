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
        app.step = 7
        async with app.run_test() as pilot:
            await pilot.press("q", "0")
            self.assertEqual(app.account_username, "q0")

    async def test_escape_leaves_account_entry(self):
        app = MoonuxInstaller()
        app.step = 7
        async with app.run_test() as pilot:
            await pilot.press("escape")
            self.assertEqual(app.mode, "normal")
            self.assertEqual(app.step, 6)


if __name__ == "__main__":
    unittest.main()
