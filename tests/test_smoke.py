import runpy
import subprocess
import sys
import tomllib
from pathlib import Path

import avilunex

ROOT = Path(__file__).resolve().parents[1]


def test_package_version_matches_project():
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert config["project"]["name"] == avilunex.__name__
    assert avilunex.__version__ == config["project"]["version"]
    assert config["project"]["requires-python"] == ">=3.11,<3.12"
    assert (ROOT / ".python-version").read_text(encoding="utf-8").strip() == "3.11"


def test_environment_report(tmp_path):
    (tmp_path / "reports").mkdir()
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_environment.py")],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    report = (tmp_path / "reports/environment_report.md").read_text(encoding="utf-8")
    assert "- OS: " in report
    assert "- Python: " in report
    assert "- PyTorch CUDA availability: " in report


def test_environment_command_handles_failures():
    command_output = runpy.run_path(str(ROOT / "scripts/check_environment.py"))["command_output"]
    assert command_output([sys.executable, "-c", "print('ready')"]) == "ready"
    assert command_output([sys.executable, "-c", "raise SystemExit(1)"]) is None
    assert command_output([str(ROOT / "missing-executable")]) is None
