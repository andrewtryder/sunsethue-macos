#!/usr/bin/env python3
"""Conservatively decide whether a change needs the complete macOS gate."""
import os
import subprocess
from pathlib import Path


def documentation(path: str) -> bool:
    # Only content with no build or validation effect is exempt. Unknowns run CI.
    return path in {"LICENSE", "CHANGELOG.md", ".release-please-manifest.json"} or (
        path.endswith(".md") and ("/" not in path or path.startswith("docs/"))
    )


def main() -> None:
    event = os.environ.get("EVENT_NAME", "")
    base = os.environ.get("BASE_SHA", "")
    required = True
    reason = "manual, missing base, or ambiguous comparison"
    if event in {"push", "pull_request"} and base and set(base) != {"0"}:
        try:
            # The PR checkout is the merge commit, so comparing against the base
            # includes all PR changes, including both sides of renames.
            subprocess.check_call(
                ["git", "merge-base", "--is-ancestor", base, "HEAD"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            raw = subprocess.check_output(
                ["git", "diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--"],
                stderr=subprocess.DEVNULL,
            )
            paths = [os.fsdecode(p) for p in raw.split(b"\0") if p]
            if paths:
                required = any(not documentation(p) for p in paths)
                reason = f"{len(paths)} changed file(s); " + ("build-relevant or unknown" if required else "documentation/release manifest only")
        except subprocess.CalledProcessError:
            pass
    value = str(required).lower()
    print(f"macOS validation: {value} ({reason})")
    if os.environ.get("GITHUB_OUTPUT"):
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as out:
            print(f"macos={value}", file=out)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
            print(f"macOS validation: **{value}** — {reason}", file=out)


if __name__ == "__main__":
    main()
