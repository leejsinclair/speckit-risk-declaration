"""A real Spec Kit host project with the extension installed by the Spec Kit CLI."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from tests import support

SPECIFY = shutil.which("specify")
INSTALLED = pathlib.Path(".specify") / "extensions" / "risk"


def specify(root, *arguments):
    process = subprocess.run(
        [SPECIFY, *arguments], cwd=root, capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL,
    )
    if process.returncode:
        raise AssertionError(f"specify {' '.join(arguments)} failed:\n{process.stdout}{process.stderr}")
    return process.stdout


@unittest.skipUnless(SPECIFY, "the Spec Kit CLI (specify) is not installed")
class HostProjectTest(unittest.TestCase):
    """One freshly initialised project per test class."""

    @classmethod
    def setUpClass(cls):
        holder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(holder.cleanup)
        cls.root = pathlib.Path(holder.name).resolve()
        specify(cls.root, "init", "--here", "--force", "--non-interactive", "--integration", "claude",
                "--ignore-agent-tools", "--script", "sh")

    @classmethod
    def install(cls, *extra):
        return specify(cls.root, "extension", "add", "--dev", str(support.ROOT), *extra)

    @classmethod
    def helper(cls, *arguments):
        """Run the installed helper from the project root, as the command does."""
        process = subprocess.run(
            ["python3", str(INSTALLED / "scripts" / "python" / "declared_risk.py"), *map(str, arguments)],
            cwd=cls.root, capture_output=True, text=True, timeout=60,
        )
        return process.returncode, process.stdout + process.stderr
