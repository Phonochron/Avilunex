"""Run release checks using the installed local Python and frontend dependencies."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--browser", action="store_true", help="Run Playwright against the configured local API"
    )
    args = parser.parse_args()
    if args.browser:
        for name in ("AVILUNEX_E2E_IMAGE", "AVILUNEX_E2E_VIDEO"):
            value = os.environ.get(name)
            if not value or not Path(value).is_absolute() or not Path(value).is_file():
                parser.error(f"{name} must point to an existing media fixture by absolute path")
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    checks = [
        ([sys.executable, "scripts/verify_release.py"], ROOT),
        (["uv", "--no-cache", "lock", "--check", "--offline"], ROOT),
        ([sys.executable, "-m", "pytest", "-q"], ROOT),
        ([sys.executable, "-m", "ruff", "check", "."], ROOT),
        ([sys.executable, "-m", "ruff", "format", "--check", "."], ROOT),
        *[
            ([npm, *command], ROOT / "frontend")
            for command in (["run", "typecheck"], ["run", "lint"], ["test"], ["run", "build"])
        ],
    ]
    failed = False
    for command, cwd in checks:
        print("Running", subprocess.list2cmdline(command), flush=True)
        failed |= subprocess.run(command, cwd=cwd, check=False).returncode != 0
    if args.browser and not failed:
        failed = (
            subprocess.run([npm, "run", "e2e"], cwd=ROOT / "frontend", check=False).returncode != 0
        )
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
