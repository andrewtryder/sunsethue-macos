#!/usr/bin/env python3
"""Check a finalized CodeQL source archive for tracked production Swift files.

Presence is a necessary condition, not proof that CodeQL extracted each file.
Review CodeQL's file-coverage and extractor diagnostics as well.
"""
import argparse
import os
import subprocess
import sys
import zipfile
from pathlib import Path

GROUPS = ("SunsetHue", "SunsetHueWidget", "SharedUI", "Sources/SunsetHueCore")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="finalized Swift database src.zip")
    args = parser.parse_args()
    try:
        raw = subprocess.check_output(["git", "ls-files", "-z", "--", *GROUPS])
        tracked = [os.fsdecode(p) for p in raw.split(b"\0") if p.endswith(b".swift")]
        with zipfile.ZipFile(args.archive) as archive:
            names = set(archive.namelist())
        missing = []
        for group in GROUPS:
            expected = [p for p in tracked if p.startswith(group + "/")]
            if not expected:
                raise ValueError(f"No tracked Swift files found under {group}")
            absent = [p for p in expected if not any(n == p or n.endswith("/" + p) for n in names)]
            print(f"{group}: {len(expected) - len(absent)}/{len(expected)} source files in archive")
            missing.extend(absent)
        if missing:
            for path in missing:
                print(f"Missing: {path}", file=sys.stderr)
            return 1
        print("Source archive coverage is necessary but does not prove successful extraction.")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        print(f"Unable to verify CodeQL source archive: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
