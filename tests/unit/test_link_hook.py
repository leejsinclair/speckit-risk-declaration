"""The Markdown link hook lets plain HTTP through only when the link's host is this machine."""
import re
import unittest

from tests import support


def hook_pattern():
    config = (support.ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    entry = re.search(r"- id: markdown-unsafe-links\n(?:(?!- id:).*\n)*?\s*entry: '(.+)'\n", config)
    return re.compile(entry.group(1), re.IGNORECASE)


class UnsafeLinkHook(unittest.TestCase):
    def check(self, targets, blocked):
        pattern = hook_pattern()
        for target in targets:
            for line in (f"[x]({target})", f"[x]: {target}"):
                with self.subTest(line):
                    self.assertEqual(blocked, bool(pattern.search(line)))

    def test_links_to_this_machine_are_allowed(self):
        self.check((
            "http://localhost", "http://localhost/a", "http://localhost:9000", "http://localhost:9000/a",
            "http://LOCALHOST/a", "http://127.0.0.1", "http://127.0.0.1:8080?q=1", "http://localhost#part",
            "<http://localhost>", "http://localhost/a@b", 'http://localhost "title"',
            "https://example.com/a", "docs/integration.md",
        ), blocked=False)

    def test_links_that_only_start_like_this_machine_are_blocked(self):
        self.check((
            "http://localhost.evil.example/a", "http://localhost-evil.example/a", "http://127.0.0.1.evil.example",
            "http://127.0.0.1@evil.example/a", "http://localhost:80@evil.example/a", "http://localhost)@evil.example",
            "http://localhost:evil/a", "<http://localhost.evil.example>",
        ), blocked=True)

    def test_autolinks_follow_the_same_rule(self):
        pattern = hook_pattern()
        for line, blocked in (
            ("<http://example.com/a>", True), ("See <http://localhost.evil.example> now.", True),
            ("<javascript:run()>", True), ("<file:///etc/hosts>", True),
            ("<http://localhost>", False), ("See <http://127.0.0.1:9000/a> now.", False),
            ("<https://example.com/a>", False),
        ):
            with self.subTest(line):
                self.assertEqual(blocked, bool(pattern.search(line)))

    def test_other_unsafe_targets_are_blocked(self):
        self.check((
            "http://example.com", "javascript:run()", "vbscript:run()", "data:text/html,x", "file:///etc/hosts",
        ), blocked=True)


if __name__ == "__main__":
    unittest.main()
