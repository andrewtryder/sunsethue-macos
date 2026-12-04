"""Regression coverage for CodeQL's source-archive completeness check."""
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "verify_codeql_sources.py"
PATHS = ("SunsetHue/App.swift", "SunsetHueWidget/Widget.swift", "SharedUI/View.swift", "Sources/SunsetHueCore/Core.swift")


class CodeQLSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        for name in PATHS:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("// test\n", encoding="utf-8")
        subprocess.run(["git", "add", *PATHS], cwd=self.root, check=True)
        self.archive = self.root / "src.zip"

    def check_archive(self, paths):
        with zipfile.ZipFile(self.archive, "w") as archive:
            for path in paths:
                archive.writestr("runner/work/project/" + path, "// test")
        return subprocess.run([sys.executable, str(SCRIPT), str(self.archive)], cwd=self.root, capture_output=True, text=True)

    def test_complete_archive_passes(self):
        result = self.check_archive(PATHS)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("does not prove successful extraction", result.stdout)

    def test_missing_app_file_fails(self):
        result = self.check_archive(PATHS[1:])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing: SunsetHue/App.swift", result.stderr)

    def test_absent_archive_fails(self):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.archive)], cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unable to verify", result.stderr)


if __name__ == "__main__":
    unittest.main()
