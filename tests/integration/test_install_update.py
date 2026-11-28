"""VO-039: reinstalling or updating the extension leaves the project's criteria alone."""
import unittest

from tests import hostproject


class InstallAndUpdate(hostproject.HostProjectTest):
    def test_an_edited_criteria_file_survives_reinstall_update_and_removal(self):
        criteria = self.root / ".specify" / "memory" / "risk-criteria.md"
        self.install()
        self.assertFalse(criteria.exists(), "installing must not create the criteria file")
        code, output = self.helper("criteria", "init")
        self.assertEqual(0, code, output)
        edited = criteria.read_bytes().replace(
            b"| financial_calculation | |", b"| financial_calculation | Elevated |") + b"\nTeam note.\n"
        criteria.write_bytes(edited)

        self.install("--force")
        self.assertEqual(edited, criteria.read_bytes())
        code, output = self.helper("criteria", "init")
        self.assertEqual(0, code, output)
        self.assertEqual(edited, criteria.read_bytes())

        hostproject.specify(self.root, "extension", "remove", "risk", "--force")
        self.assertEqual(edited, criteria.read_bytes())
        self.install()
        self.assertEqual(edited, criteria.read_bytes())


if __name__ == "__main__":
    unittest.main()
