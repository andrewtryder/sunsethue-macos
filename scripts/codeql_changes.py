#!/usr/bin/env python3
"""Select CodeQL languages from an ancestor diff; unknown changes select all."""
import json
import os
import re
import subprocess
from pathlib import Path

LANGUAGES = ('swift', 'python', 'javascript-typescript', 'actions')
VERSION = r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?'
PATTERNS = {
    '.release-please-manifest.json': rf'(?m)^(  "\.": "){VERSION}("\s*)$',
    'Config/Version.xcconfig': rf'(?m)^(MARKETING_VERSION = ){VERSION}( // x-release-please-version)$',
    'project.yml': rf'(?m)^(    MARKETING_VERSION: "){VERSION}(" # x-release-please-version)$',
    'Sources/SunsetHueCore/Constants.swift': rf'(?m)^(    public static let marketingVersion = "){VERSION}(" // x-release-please-version)$',
    'SunsetHue.xcodeproj/project.pbxproj': rf'(?m)^(\s*MARKETING_VERSION = ){VERSION}(;)$',
}


def version_only(path, base):
    try:
        modes = []
        for revision in (base, 'HEAD'):
            tree = subprocess.check_output(
                ['git', 'ls-tree', revision, '--', path], stderr=subprocess.DEVNULL
            ).split(b'\t', 1)[0].split()
            modes.append(tree[:2])
        if modes != [[b'100644', b'blob'], [b'100644', b'blob']]:
            return None
        old = subprocess.check_output(['git', 'show', f'{base}:{path}'], stderr=subprocess.DEVNULL).decode('utf-8')
        new = subprocess.check_output(['git', 'show', f'HEAD:{path}'], stderr=subprocess.DEVNULL).decode('utf-8')
    except (subprocess.CalledProcessError, UnicodeError):
        return None
    pattern = PATTERNS[path]
    if path == '.release-please-manifest.json':
        try:
            if any(set(json.loads(text)) != {'.'} for text in (old, new)):
                return None
        except (ValueError, TypeError):
            return None
    # Capture the version separately; groups in PATTERNS delimit the field.
    field_pattern = pattern.replace(VERSION, f'({VERSION})', 1)
    old_values = {match[1] for match in re.findall(field_pattern, old)}
    new_values = {match[1] for match in re.findall(field_pattern, new)}
    old_normal, old_count = re.subn(pattern, r'\g<1>VERSION\g<2>', old)
    new_normal, new_count = re.subn(pattern, r'\g<1>VERSION\g<2>', new)
    expected = 2 if path.endswith('project.pbxproj') else 1
    if (old_count == new_count == expected and old_normal == new_normal
            and len(old_values) == len(new_values) == 1 and old_values != new_values):
        return next(iter(old_values)), next(iter(new_values))
    return None


def classify(event, base):
    selected = set()
    versions = set()
    if event not in {'push', 'pull_request'} or not re.fullmatch(r'[0-9a-fA-F]{40}', base) or set(base) == {'0'}:
        return set(LANGUAGES), 'manual or ambiguous comparison'
    try:
        subprocess.check_call(['git', 'merge-base', '--is-ancestor', base, 'HEAD'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raw = subprocess.check_output(['git', 'diff', '--no-renames', '--name-only', '-z', base, 'HEAD', '--'], stderr=subprocess.DEVNULL)
        paths = [os.fsdecode(p) for p in raw.split(b'\0') if p]
        if not paths:
            return set(LANGUAGES), 'empty comparison'
        for path in paths:
            if path in PATTERNS:
                transition = version_only(path, base)
                if transition is None:
                    return set(LANGUAGES), f'non-version or ambiguous change: {path}'
                versions.add(transition)
                continue
            if path in {'LICENSE', 'CHANGELOG.md'} or (path.endswith('.md') and ('/' not in path or path.startswith('docs/'))):
                continue
            # These files are not inputs to the traced production build or its
            # security and extraction checks. Unknown Python remains full-scan.
            if (path == 'scripts/verify_release_metadata.py' or
                    (path.startswith('scripts/tests/') and path.endswith('.py')
                     and 'codeql' not in path and 'ci_changes' not in path)):
                selected.add('python')
            elif path.startswith('scripts/tests/fixtures/') and path.endswith(('.js', '.jsx', '.ts', '.tsx')):
                selected.add('javascript-typescript')
            else:
                return set(LANGUAGES), f'build, security, or unknown change: {path}'
    except (OSError, subprocess.CalledProcessError):
        return set(LANGUAGES), 'unavailable or ambiguous comparison'
    if len(versions) > 1:
        return set(LANGUAGES), 'inconsistent version changes'
    return selected, f'{len(paths)} changed file(s)'


def main():
    selected, reason = classify(os.environ.get('EVENT_NAME', ''), os.environ.get('BASE_SHA', ''))
    swift = str('swift' in selected).lower()
    interpreted = [language for language in LANGUAGES[1:] if language in selected]
    print(f'CodeQL: swift={swift} interpreted={interpreted} ({reason})')
    if os.environ.get('GITHUB_OUTPUT'):
        with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as out:
            print(f'swift={swift}\ninterpreted={json.dumps(interpreted, separators=(",", ":"))}', file=out)


if __name__ == '__main__':
    main()
