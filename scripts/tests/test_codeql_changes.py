"""Exercise CodeQL selection with real commits and conservative fallbacks."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'codeql_changes.py'
WORKFLOW = SCRIPT.parents[1] / '.github/workflows/codeql.yml'
ALL = {'swift', 'python', 'javascript-typescript', 'actions'}


class CodeQLChangesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git('init', '-q')
        self.git('config', 'user.email', 'ci@example.invalid')
        self.git('config', 'user.name', 'CI')
        self.write('Sources/SunsetHueCore/Constants.swift', '    public static let marketingVersion = "1.6.0" // x-release-please-version\n')
        self.write('project.yml', '    MARKETING_VERSION: "1.6.0" # x-release-please-version\n')
        self.write('Config/Version.xcconfig', 'MARKETING_VERSION = 1.6.0 // x-release-please-version\n')
        self.write('.release-please-manifest.json', '{\n  ".": "1.6.0"\n}\n')
        self.write('SunsetHue.xcodeproj/project.pbxproj', '    MARKETING_VERSION = 1.6.0;\n    MARKETING_VERSION = 1.6.0;\n')
        self.write('source.swift', 'old\n')
        self.commit()
        self.base = self.git('rev-parse', 'HEAD').strip()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True)

    def write(self, path, value):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value)

    def commit(self):
        self.git('add', '-A')
        self.git('commit', '-qm', 'change')

    def classify(self, base=None, event='pull_request'):
        output = self.repo / 'output'
        env = dict(os.environ, EVENT_NAME=event, BASE_SHA=self.base if base is None else base, GITHUB_OUTPUT=str(output))
        subprocess.check_call([sys.executable, str(SCRIPT)], cwd=self.repo, env=env, stdout=subprocess.DEVNULL)
        data = dict(line.split('=', 1) for line in output.read_text().splitlines())
        output.unlink()
        return set(json.loads(data['interpreted'])) | ({'swift'} if data['swift'] == 'true' else set())

    def test_documentation(self):
        self.write('README.md', 'docs')
        self.commit()
        self.assertEqual(self.classify(), set())

    def test_version_only(self):
        self.write('Sources/SunsetHueCore/Constants.swift', '    public static let marketingVersion = "1.7.0" // x-release-please-version\n')
        self.write('project.yml', '    MARKETING_VERSION: "1.7.0" # x-release-please-version\n')
        self.write('Config/Version.xcconfig', 'MARKETING_VERSION = 1.7.0 // x-release-please-version\n')
        self.write('.release-please-manifest.json', '{\n  ".": "1.7.0"\n}\n')
        self.write('SunsetHue.xcodeproj/project.pbxproj', '    MARKETING_VERSION = 1.7.0;\n    MARKETING_VERSION = 1.7.0;\n')
        self.write('CHANGELOG.md', 'release notes')
        self.commit()
        self.assertEqual(self.classify(), set())

    def test_version_bump_in_real_release_files(self):
        root = SCRIPT.parents[1]
        paths = ['.release-please-manifest.json', 'Config/Version.xcconfig',
                 'project.yml', 'Sources/SunsetHueCore/Constants.swift',
                 'SunsetHue.xcodeproj/project.pbxproj']
        version = json.loads((root / paths[0]).read_text())['.']
        major, minor, patch = version.split('-', 1)[0].split('.')
        next_version = f'{major}.{minor}.{int(patch) + 1}'
        for path in paths:
            self.write(path, (root / path).read_text())
        self.commit()
        base = self.git('rev-parse', 'HEAD').strip()
        for path in paths:
            content = (self.repo / path).read_text()
            self.assertIn(version, content, path)
            self.write(path, content.replace(version, next_version))
        self.commit()
        self.assertEqual(self.classify(base=base), set())

    def test_mixed_version_and_source(self):
        self.write('Sources/SunsetHueCore/Constants.swift', '    public static let marketingVersion = "1.7.0" // x-release-please-version\nmalicious()\n')
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_manifest_non_version_change_is_full(self):
        self.write('.release-please-manifest.json', '{\n  ".": "1.7.0",\n  "other": "1.0.0"\n}\n')
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_inconsistent_version_changes_are_full(self):
        self.write('project.yml', '    MARKETING_VERSION: "1.7.0" # x-release-please-version\n')
        self.write('.release-please-manifest.json', '{\n  ".": "1.8.0"\n}\n')
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_version_file_mode_change_is_full(self):
        self.write('project.yml', '    MARKETING_VERSION: "1.7.0" # x-release-please-version\n')
        (self.repo / 'project.yml').chmod(0o755)
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_interpreted_languages(self):
        self.write('scripts/tests/test_example.py', 'pass')
        self.write('scripts/tests/fixtures/example.js', '1')
        self.commit()
        self.assertEqual(self.classify(), {'python', 'javascript-typescript'})

    def test_release_metadata_python_runs_python_only(self):
        self.write('scripts/verify_release_metadata.py', 'print("version")\n')
        self.commit()
        self.assertEqual(self.classify(), {'python'})

    def test_unrecognized_python_is_full(self):
        self.write('scripts/unknown.py', 'pass\n')
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_deleted_and_renamed_source(self):
        self.git('mv', 'source.swift', 'README.md')
        self.commit()
        self.assertEqual(self.classify(), ALL)
        self.assertEqual(self.classify(event='push'), ALL)

    def test_deleted_source(self):
        (self.repo / 'source.swift').unlink()
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_renamed_interpreted_file_to_source(self):
        self.write('scripts/tests/test_example.py', 'pass')
        self.commit()
        base = self.git('rev-parse', 'HEAD').strip()
        self.git('mv', 'scripts/tests/test_example.py', 'new.swift')
        self.commit()
        self.assertEqual(self.classify(base=base), ALL)

    def test_configuration_change_and_missing_version_file(self):
        (self.repo / 'project.yml').unlink()
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_security_and_unknown(self):
        self.write('.github/workflows/security.yml', 'name: test')
        self.commit()
        self.assertEqual(self.classify(), ALL)

    def test_security_verifier_dependency_and_build_changes_are_full(self):
        for path in ['scripts/verify_codeql_coverage.py', '.github/codeql/swift-coverage/Coverage.ql',
                     'Package.swift', 'Package.resolved', '.github/workflows/codeql.yml']:
            with self.subTest(path=path):
                base = self.git('rev-parse', 'HEAD').strip()
                self.write(path, 'changed\n')
                self.commit()
                self.assertEqual(self.classify(base=base), ALL)

    def test_empty_diff_is_ambiguous(self):
        self.assertEqual(self.classify(), ALL)

    def test_deleted_python_metadata_verifier_selects_python(self):
        self.write('scripts/verify_release_metadata.py', 'print("version")\n')
        self.commit()
        base = self.git('rev-parse', 'HEAD').strip()
        (self.repo / 'scripts/verify_release_metadata.py').unlink()
        self.commit()
        self.assertEqual(self.classify(base=base), {'python'})

    def test_ambiguous_history_and_manual(self):
        self.assertEqual(self.classify(base='0' * 40, event='push'), ALL)
        self.assertEqual(self.classify(base='f' * 40), ALL)
        self.assertEqual(self.classify(event='schedule'), ALL)
        self.assertEqual(self.classify(event='workflow_dispatch'), ALL)
        self.git('checkout', '-qb', 'other')
        self.write('other.md', 'other')
        self.commit()
        other = self.git('rev-parse', 'HEAD').strip()
        self.git('checkout', '-q', '--detach', self.base)
        self.write('README.md', 'docs')
        self.commit()
        self.assertEqual(self.classify(base=other, event='push'), ALL)


class WorkflowGateTests(unittest.TestCase):
    def test_selected_failures_and_missing_results_fail_gate(self):
        workflow = WORKFLOW.read_text()
        marker = '      - name: Verify selected analyses completed\n        run: |\n'
        script = workflow.split(marker, 1)[1]
        script = '\n'.join(line[10:] for line in script.splitlines())
        cases = [
            ('success', 'true', '["python"]', 'success', 'success', True),
            ('success', 'false', '[]', 'skipped', 'skipped', True),
            ('failure', '', '', 'skipped', 'skipped', False),
            ('success', 'true', '["python"]', 'failure', 'success', False),
            ('success', 'true', '["python"]', 'skipped', 'success', False),
            ('success', 'true', '["python"]', 'success', 'failure', False),
            ('success', 'true', '["python"]', 'success', 'skipped', False),
            ('success', 'false', '[]', 'success', 'skipped', False),
            ('success', 'false', '', 'skipped', 'skipped', False),
        ]
        for changes, swift, interpreted, swift_result, interpreted_result, expected in cases:
            with self.subTest(changes=changes, swift=swift, interpreted=interpreted,
                              swift_result=swift_result, interpreted_result=interpreted_result):
                env = dict(os.environ, CHANGES=changes, SWIFT_REQUIRED=swift,
                           INTERPRETED_REQUIRED=interpreted, SWIFT_RESULT=swift_result,
                           INTERPRETED_RESULT=interpreted_result)
                result = subprocess.run(['bash', '-c', script], env=env, check=False,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual(result.returncode == 0, expected)

    def test_push_and_scheduled_runs_have_unique_concurrency_groups(self):
        workflow = WORKFLOW.read_text()
        self.assertIn("github.event_name == 'pull_request' && github.ref || github.run_id", workflow)


if __name__ == '__main__':
    unittest.main()
