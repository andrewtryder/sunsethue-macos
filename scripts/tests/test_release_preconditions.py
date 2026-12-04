"""Verify release preconditions without building, deleting artifacts, or uploading."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]


class ReleasePreconditionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "scripts/lib").mkdir(parents=True)
        for name in ("package-unsigned.sh", "release-local.sh", "lib/app-tools.sh"):
            shutil.copy(SCRIPTS / name, self.root / "scripts" / name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.env = dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}")
        self.env.pop("DRY_RUN", None)
        self.env.pop("FULL_VALIDATION", None)
        for tool in ("xcodebuild", "xcrun", "gh", "hdiutil", "lipo", "xcodegen", "shasum", "python3"):
            self.stub(tool, "exit 0\n")
        self.stub("uname", 'echo Darwin\n')

    def stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/bash\n" + body, encoding="utf-8")
        path.chmod(0o755)

    def test_invalid_metadata_preserves_existing_artifacts(self):
        (self.root / "dist").mkdir()
        (self.root / "dist/keep.dmg").write_text("existing")
        self.stub("python3", "exit 1\n")
        result = subprocess.run(["bash", "scripts/package-unsigned.sh"], cwd=self.root, env=self.env, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.root / "dist/keep.dmg").exists())

    def test_untracked_source_blocks_release(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "ci@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "CI"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "scripts", "bin"], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "initial"], cwd=self.root, check=True)
        (self.root / "Untracked.swift").write_text("let x = 1\n")
        result = subprocess.run(["bash", "scripts/release-local.sh", "1.2.3"], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("uncommitted changes", result.stderr)
        self.assertIn("Untracked.swift", result.stderr)


    def test_annotated_remote_tag_at_head_passes_tag_checks(self):
        remote = tempfile.TemporaryDirectory()
        self.addCleanup(remote.cleanup)
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.root, text=True, stderr=subprocess.DEVNULL).strip()
        git("init", "-q")
        git("config", "user.email", "ci@example.invalid")
        git("config", "user.name", "CI")
        git("branch", "-M", "main")
        self.stub("swift", "exit 42\n")
        git("add", "scripts", "bin")
        git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "initial")
        git("tag", "-a", "v1.2.3", "-m", "release")
        git("init", "--bare", "-q", remote.name)
        git("remote", "add", "origin", remote.name)
        git("push", "-q", "origin", "main", "refs/tags/v1.2.3")
        result = subprocess.run(["bash", "scripts/release-local.sh", "1.2.3"], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Running standard unit tests", result.stdout)
        self.assertNotIn("remote tag v1.2.3", result.stderr)

    def test_remote_tag_must_match_local_head(self):
        remote = tempfile.TemporaryDirectory()
        self.addCleanup(remote.cleanup)
        def git(*args, cwd=None):
            return subprocess.check_output(["git", *args], cwd=cwd or self.root, text=True, stderr=subprocess.DEVNULL).strip()
        git("init", "-q")
        git("config", "user.email", "ci@example.invalid")
        git("config", "user.name", "CI")
        git("branch", "-M", "main")
        git("add", "scripts", "bin")
        git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "initial")
        first = git("rev-parse", "HEAD")
        git("-c", "core.hooksPath=/dev/null", "commit", "--allow-empty", "-qm", "other")
        git("tag", "v1.2.3")
        git("init", "--bare", "-q", remote.name)
        git("remote", "add", "origin", remote.name)
        git("push", "-q", "origin", "main", "refs/tags/v1.2.3")
        git("reset", "--hard", "-q", first)
        git("tag", "-f", "v1.2.3")
        result = subprocess.run(["bash", "scripts/release-local.sh", "1.2.3"], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("remote tag v1.2.3", result.stderr)
        self.assertIn("does not point to HEAD", result.stderr)


if __name__ == "__main__":
    unittest.main()
