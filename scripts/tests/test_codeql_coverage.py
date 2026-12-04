"""Verify CodeQL production-coverage failures are not hidden by archive presence."""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "verify_codeql_coverage.py"
PRODUCTION = ("SunsetHue/App.swift", "SunsetHueWidget/Widget.swift", "SharedUI/View.swift", "Sources/SunsetHueCore/Core.swift")
TEST_FILE = "Tests/CoreTests/Test.swift"


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        for path in (*PRODUCTION, TEST_FILE):
            file = self.root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("// fixture\n", encoding="utf-8")
        subprocess.run(["git", "add", *PRODUCTION, TEST_FILE], cwd=self.root, check=True)
        self.csv = self.root / "coverage.csv"

    def check(self, files):
        with self.csv.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(["col0", "col1", "col2"])
            writer.writerows((path, "1", "0") for path in files)
        return subprocess.run([sys.executable, str(SCRIPT), str(self.csv)], cwd=self.root, capture_output=True, text=True)

    def test_production_scanned_with_test_exclusion(self):
        result = self.check(PRODUCTION)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Unscanned test: " + TEST_FILE, result.stdout)

    def test_missing_production_fails(self):
        result = self.check(PRODUCTION[1:])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unscanned production file: " + PRODUCTION[0], result.stderr)

    def test_compiler_errors_fail(self):
        self.check(PRODUCTION)
        text = self.csv.read_text(encoding="utf-8")
        self.csv.write_text(text.replace("SunsetHue/App.swift,1,0", "SunsetHue/App.swift,1,1"), encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.csv)], cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Compiler errors in production file", result.stderr)

    def test_invalid_coverage_fails(self):
        self.csv.write_text("bad header\n", encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.csv)], cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
