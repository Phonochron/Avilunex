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
