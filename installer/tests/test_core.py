import unittest
from unittest.mock import patch

from moonux_installer.accounts import validate_account
from moonux_installer.orchestrator import InstallationError, InstallationStage, run_installation
from moonux_installer.dnf_install import create_dnf_command
from moonux_installer.package_plan import create_package_plan
from moonux_installer.storage import get_installation_plan, list_disks
from moonux_installer.target import validate_target


class AccountTests(unittest.TestCase):
    def test_valid_account(self):
        self.assertTrue(validate_account("moonux_user", "a-secure-test-passphrase"))

    def test_invalid_username_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_account("Bad Name", "a-secure-test-passphrase")

    def test_short_password_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_account("moonux", "short")

    def test_password_delimiters_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_account("moonux", "valid-length:password")


class PackagePlanTests(unittest.TestCase):
    def test_gaming_choice_controls_optional_packages(self):
        without_gaming = create_package_plan("uefi", "no")
        with_gaming = create_package_plan("uefi", "yes")
        self.assertNotIn("steam", without_gaming["packages"])
        self.assertIn("steam", with_gaming["packages"])
        self.assertEqual(without_gaming["dry_run"], True)
        self.assertEqual(with_gaming["executed"], False)

    def test_package_plan_has_no_duplicates(self):
        plan = create_package_plan("bios", "yes")
        self.assertEqual(len(plan["packages"]), len(set(plan["packages"])))

    def test_dnf_command_remains_dry_run(self):
        plan = create_package_plan("uefi", "no")
        command = create_dnf_command(plan, "/tmp/moonux-test-root")
        self.assertIn("--setopt=tsflags=test", command["command"])
        self.assertFalse(command["executed"])


class StoragePlanTests(unittest.TestCase):
    @patch("moonux_installer.storage.list_disks")
    def test_partition_plan_is_only_a_plan(self, list_disks):
        list_disks.return_value = [{
            "type": "disk",
            "path": "/dev/testdisk",
            "name": "testdisk",
            "size": 64 * 1024 ** 3,
            "model": "Test disk",
            "eligible": True,
            "reasons": [],
        }]
        plan = get_installation_plan("/dev/testdisk", "uefi")
        self.assertEqual(plan["disk"], "/dev/testdisk")
        self.assertTrue(plan["destructive"])
        self.assertFalse(plan["executed"])
        self.assertEqual(sum(p["size_bytes"] for p in plan["partitions"]), plan["size_bytes"])

    @patch("moonux_installer.storage._read_devices")
    def test_mounted_and_swap_disks_are_not_eligible(self, read_devices):
        read_devices.return_value = [
            {
                "name": "mounted-disk", "path": "/dev/mounted", "size": 64 * 1024 ** 3,
                "type": "disk", "rm": False, "ro": False,
                "children": [{"mountpoints": ["/"], "fstype": "btrfs"}],
            },
            {
                "name": "swap-disk", "path": "/dev/swapdisk", "size": 64 * 1024 ** 3,
                "type": "disk", "rm": False, "ro": False,
                "children": [{"mountpoints": [], "fstype": "swap"}],
            },
        ]
        disks = list_disks()
        self.assertFalse(disks[0]["eligible"])
        self.assertIn("Contains mounted filesystems", disks[0]["reasons"])
        self.assertFalse(disks[1]["eligible"])
        self.assertIn("Contains a swap partition", disks[1]["reasons"])

    def test_host_root_is_rejected_as_target(self):
        with self.assertRaises(ValueError):
            validate_target("/")

    def test_relative_target_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_target("tmp/moonux")




class OrchestratorTests(unittest.TestCase):
    def test_success_reports_progress_after_each_stage(self):
        events = []
        stages = [
            InstallationStage("Prepare", lambda: "prepared"),
            InstallationStage("Configure", lambda: "configured"),
        ]

        result = run_installation(stages, events.append)

        self.assertTrue(result["success"])
        self.assertEqual(result["completed"], 2)
        self.assertEqual(result["percent"], 100)
        self.assertEqual([e["percent"] for e in events if e["event"] == "completed"], [50, 100])

    def test_failure_stops_later_stages(self):
        events = []
        later_stage = unittest.mock.Mock()

        def fail():
            raise RuntimeError("test failure")

        stages = [
            InstallationStage("Prepare", lambda: None),
            InstallationStage("Install", fail),
            InstallationStage("Finish", later_stage),
        ]

        with self.assertRaises(InstallationError) as caught:
            run_installation(stages, events.append)

        self.assertEqual(caught.exception.stage, "Install")
        self.assertEqual([e["event"] for e in events][-1], "failed")
        later_stage.assert_not_called()

    def test_empty_stage_list_is_rejected(self):
        with self.assertRaises(ValueError):
            run_installation([])

    def test_duplicate_stage_names_are_rejected(self):
        stages = [
            InstallationStage("Prepare", lambda: None),
            InstallationStage("Prepare", lambda: None),
        ]
        with self.assertRaises(ValueError):
            run_installation(stages)


if __name__ == "__main__":
    unittest.main()
