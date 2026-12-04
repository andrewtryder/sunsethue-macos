"""Exercise release metadata checks against a small, isolated repository."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "verify_release_metadata.py"
spec = importlib.util.spec_from_file_location("release_metadata", SCRIPT)
metadata = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metadata)


class ReleaseMetadataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.write("Config/Version.xcconfig", "MARKETING_VERSION = 1.2.3\nCURRENT_PROJECT_VERSION = 4\n")
        self.write("project.yml", 'MARKETING_VERSION: "1.2.3"\nCURRENT_PROJECT_VERSION: 4\n')
        self.write("Sources/SunsetHueCore/Constants.swift", 'public static let marketingVersion = "1.2.3"\n')
        self.write(".release-please-manifest.json", '{".": "1.2.3"}')
        self.write("SunsetHue.xcodeproj/project.pbxproj", "MARKETING_VERSION = 1.2.3;\nCURRENT_PROJECT_VERSION = 4;\n")

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def test_consistent_metadata(self):
        self.assertEqual(metadata.verify(self.root), "1.2.3")

    def test_stale_generated_marketing_version_fails(self):
        self.write("SunsetHue.xcodeproj/project.pbxproj", "MARKETING_VERSION = 1.2.2;\nCURRENT_PROJECT_VERSION = 4;\n")
        with self.assertRaises(metadata.VersionError):
            metadata.verify(self.root)

    def test_stale_build_number_fails(self):
        self.write("SunsetHue.xcodeproj/project.pbxproj", "MARKETING_VERSION = 1.2.3;\nCURRENT_PROJECT_VERSION = 3;\n")
        with self.assertRaises(metadata.VersionError):
            metadata.verify(self.root)

    def test_missing_generated_versions_fail(self):
        self.write("SunsetHue.xcodeproj/project.pbxproj", "")
        with self.assertRaises(metadata.VersionError):
            metadata.verify(self.root)


if __name__ == "__main__":
    unittest.main()
