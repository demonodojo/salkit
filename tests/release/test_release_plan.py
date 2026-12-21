import unittest

from scripts.release_plan import plan, version_key


class ReleasePlanTests(unittest.TestCase):
    def test_existing_version_is_noop(self):
        self.assertEqual(plan("0.2.1", ["v0.2.1"]), {"publish": "false"})

    def test_patch_bump(self):
        self.assertEqual(plan("0.2.2", ["v0.2.1"]),
                         {"publish": "true", "tag": "v0.2.2", "prerelease": "false"})

    def test_minor_and_major_bumps(self):
        for version in ("0.3.0", "1.0.0"):
            self.assertEqual(plan(version, ["v0.2.1"])["publish"], "true")

    def test_downgrade_and_old_rerun_are_noop(self):
        self.assertEqual(plan("0.2.0", ["v0.2.1"]), {"publish": "false"})

    def test_retry_after_failed_ci_can_publish(self):
        self.assertEqual(plan("0.2.2", ["v0.2.1"])["tag"], "v0.2.2")

    def test_prerelease(self):
        self.assertEqual(plan("0.3.0-rc.2", ["v0.2.1", "v0.3.0-rc.1"]),
                         {"publish": "true", "tag": "v0.3.0-rc.2", "prerelease": "true"})
        self.assertLess(version_key("0.3.0-rc.2"), version_key("0.3.0-rc.10"))
        self.assertLess(version_key("0.3.0-rc.10"), version_key("0.3.0"))
        self.assertEqual(plan("0.3.0", ["v0.3.0-rc.10"])["publish"], "true")
        self.assertEqual(plan("0.3.0-rc.1", ["v0.3.0"])["publish"], "false")

    def test_first_release_and_unrelated_tags(self):
        self.assertEqual(plan("0.1.0", ["nightly", "vbroken"])["publish"], "true")

    def test_invalid_versions(self):
        for version in ("", "v0.3.0", "01.2.3", "0.2", "0.2.3-01", "0.2.3+build"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                plan(version, [])


if __name__ == "__main__":
    unittest.main()
