"""VO-001: installing registers one command and two optional hooks."""
import re
import unittest

from tests import hostproject


class Manifest(hostproject.HostProjectTest):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        try:
            cls.output, cls.failure = cls.install(), None
        except AssertionError as error:
            cls.output, cls.failure = "", str(error)

    def setUp(self):
        self.assertIsNone(self.failure, self.failure)

    def hooks(self, event):
        """The lines of this extension's entry under one hook event of extensions.yml."""
        text = (self.root / ".specify" / "extensions.yml").read_text()
        section = re.search(rf"^  {event}:\n((?:  [- ].*\n|\n)+)", text, re.M)
        self.assertIsNotNone(section, text)
        return section.group(1)

    def test_one_command_is_installed_and_can_be_run_directly(self):
        skills = [path.name for path in (self.root / ".claude" / "skills").iterdir() if "risk" in path.name]
        self.assertEqual(["speckit-risk-assess"], skills)
        manifest = (self.root / hostproject.INSTALLED / "extension.yml").read_text()
        self.assertEqual(["speckit.risk.assess"], sorted(set(re.findall(r'speckit\.risk\.[a-z-]+', manifest))))
        self.assertTrue((self.root / hostproject.INSTALLED / "commands" / "speckit.risk.assess.md").is_file())

    def test_both_hooks_are_registered_and_optional(self):
        for event in ("before_plan", "after_tasks"):
            with self.subTest(event):
                entry = self.hooks(event)
                self.assertIn("speckit.risk.assess", entry)
                self.assertIn("optional: true", entry)
                self.assertNotIn("optional: false", entry)
                self.assertIn("prompt:", entry)

    def test_nothing_from_the_extension_repository_leaks_into_the_project(self):
        installed = {path.name for path in (self.root / hostproject.INSTALLED).iterdir()}
        # .specify-dev is Spec Kit's own cache for an extension installed with --dev.
        self.assertLessEqual(installed, {"extension.yml", "commands", "templates", "scripts", "docs", "examples",
                                         "README.md", "LICENSE", "CHANGELOG.md", ".specify-dev"})
        self.assertEqual([], list((self.root / ".specify" / "presets").glob("*risk*")))


if __name__ == "__main__":
    unittest.main()
