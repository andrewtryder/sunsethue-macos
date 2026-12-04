"""Exercise quality-gate argument handling and failure propagation."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

QUALITY = Path(__file__).resolve().parents[1] / "quality.sh"


class QualityScriptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "scripts").mkdir()
        shutil.copy(QUALITY, self.root / "scripts/quality.sh")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "args.log"
        self.env = dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}", ARGS_LOG=str(self.log))
        for name in ("swiftformat", "swiftlint", "swift"):
            self.stub(name, 'printf "%s\\n" "$@" >> "$ARGS_LOG"\nexit 0\n')
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def stub(self, name, body):
        tool = self.bin / name
        tool.write_text("#!/bin/bash\n" + body, encoding="utf-8")
        tool.chmod(0o755)

    def run_quality(self, mode):
        return subprocess.run(["bash", "scripts/quality.sh", mode], cwd=self.root, env=self.env, capture_output=True, text=True)

    def test_staged_filename_with_spaces_is_one_argument(self):
        (self.root / "File With Spaces.swift").write_text("let value = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "File With Spaces.swift"], cwd=self.root, check=True)
        result = self.run_quality("--staged")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines().count("File With Spaces.swift"), 2)

    def test_failed_git_query_fails_gate(self):
        self.stub("git", "exit 42\n")
        result = self.run_quality("--staged")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unable to read staged files", result.stderr)

    def test_failed_shell_enumeration_fails_gate(self):
        self.stub("find", "exit 42\n")
        result = self.run_quality("--full")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unable to enumerate shell scripts", result.stderr)

    def test_failed_swift_test_fails_gate(self):
        self.stub("swift", "exit 42\n")
        result = self.run_quality("--full")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unit tests failed", result.stderr)


if __name__ == "__main__":
    unittest.main()
