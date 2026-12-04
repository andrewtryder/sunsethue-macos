#!/usr/bin/env python3
"""Verify production Swift files have extracted source locations in CodeQL."""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path

from verify_codeql_sources import GROUPS


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coverage", type=Path, help="CSV decoded from Coverage.ql")
    args = parser.parse_args()
    try:
        raw = subprocess.check_output(["git", "ls-files", "-z", "--"])
        tracked = {os.fsdecode(p) for p in raw.split(b"\0") if p.endswith(b".swift")}
        with args.coverage.open(newline="", encoding="utf-8") as source:
            rows = list(csv.reader(source))
        if not rows or rows[0] != ["col0", "col1", "col2"]:
            raise ValueError("Unexpected coverage CSV header")
        scanned = set()
        errors = {}
        for row in rows[1:]:
            if len(row) != 3 or int(row[1]) <= 0 or int(row[2]) < 0:
                raise ValueError(f"Invalid coverage row: {row!r}")
            scanned.add(row[0])
            errors[row[0]] = int(row[2])
        missing_production = []
        for group in GROUPS:
            expected = {path for path in tracked if path.startswith(group + "/")}
            if not expected:
                raise ValueError(f"No tracked Swift files found under {group}")
            missing = sorted(expected - scanned)
            print(f"{group}: {len(expected) - len(missing)}/{len(expected)} files have extracted code")
            missing_production.extend(missing)
            for path in sorted(expected & scanned):
                if errors[path]:
                    print(f"Compiler errors in production file: {path} ({errors[path]})", file=sys.stderr)
                    missing_production.append(path)
        tests = {path for path in tracked if path.startswith("Tests/")}
        missing_tests = sorted(tests - scanned)
        print(f"Tests: {len(tests) - len(missing_tests)}/{len(tests)} files have extracted code")
        for path in missing_tests:
            print(f"Unscanned test: {path}")
        if "Package.swift" in tracked:
            print(f"Package.swift: {'scanned' if 'Package.swift' in scanned else 'unscanned'}")
        for path in missing_production:
            print(f"Unscanned production file: {path}", file=sys.stderr)
        return 1 if missing_production else 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Unable to verify CodeQL extraction coverage: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
