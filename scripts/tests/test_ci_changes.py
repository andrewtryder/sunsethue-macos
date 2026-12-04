"""Regression tests for the conservative CI change classifier."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'ci_changes.py'


class ChangeDetectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.email', 'ci@example.invalid')
        self.git('config', 'user.name', 'CI')
        (self.repo / 'source.swift').write_text('old')
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        self.base = self.git('rev-parse', 'HEAD').strip()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True)

    def classify(self, base=None, event='pull_request'):
        env = dict(os.environ, EVENT_NAME=event, BASE_SHA=self.base if base is None else base)
        env.pop('GITHUB_OUTPUT', None)
        env.pop('GITHUB_STEP_SUMMARY', None)
        return subprocess.check_output([sys.executable, str(SCRIPT)], cwd=self.repo, env=env, text=True)

    def commit(self):
        self.git('add', '-A')
        self.git('commit', '-qm', 'change')

    def test_documentation_only(self):
        (self.repo / 'README.md').write_text('docs')
        self.commit()
        self.assertIn('validation: false', self.classify())

    def test_source_and_release_title_do_not_skip(self):
        (self.repo / 'source.swift').write_text('new')
        self.commit()
        self.assertIn('validation: true', self.classify())

    def test_rename_from_source_to_documentation(self):
        self.git('mv', 'source.swift', 'README.md')
        self.commit()
        self.assertIn('validation: true', self.classify())

    def test_deleted_source_requires_macos(self):
        (self.repo / 'source.swift').unlink()
        self.commit()
        self.assertIn('validation: true', self.classify(event='push'))

    def test_divergent_push_requires_macos(self):
        self.git('checkout', '-qb', 'other')
        (self.repo / 'other.md').write_text('other branch')
        self.commit()
        other = self.git('rev-parse', 'HEAD').strip()
        self.git('checkout', '-q', '--detach', self.base)
        (self.repo / 'README.md').write_text('docs')
        self.commit()
        self.assertIn('validation: true', self.classify(base=other, event='push'))

    def test_missing_base_and_manual_are_full(self):
        self.assertIn('validation: true', self.classify(base='0' * 40, event='push'))
        self.assertIn('validation: true', self.classify(event='workflow_dispatch'))
        self.assertIn('validation: true', self.classify(base='bad', event='push'))


if __name__ == '__main__':
    unittest.main()
