import json
import subprocess
import sys
import tomllib
from pathlib import Path

import avilunex
import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_package_and_environment():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    environment = yaml.safe_load((ROOT / "environment.yml").read_text(encoding="utf-8"))
    assert project["project"]["name"] == environment["name"] == avilunex.__name__
    assert project["project"]["requires-python"] == ">=3.11,<3.12"
    assert "python=3.11" in environment["dependencies"]


def test_project_configuration():
    config = yaml.safe_load((ROOT / "configs/project.yaml").read_text(encoding="utf-8"))
    assert config["phase"] == 0
    assert config["dataset"]["doi"] == "10.5281/zenodo.16686320"
    for key in ("raw_dir", "metadata_dir"):
        assert (ROOT / config["dataset"][key]).is_dir()
    assert config["experiments"] == {
        "seed": 42,
        "image_sizes": [640, 960],
        "baseline": "yolov10n",
        "alternative": "yolo11n",
        "optional_candidate": "yolo11s",
    }


def test_environment_diagnostics():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_environment.py")],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    report = json.loads(result.stdout)
    assert report["python"]
    assert report["platform"]
    assert report["cuda_available"] in (True, False, None)
