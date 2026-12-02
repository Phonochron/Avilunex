import subprocess
import sys
from pathlib import Path


def test_deployment_profile_fails_closed():
    script = Path(__file__).resolve().parents[2] / "scripts/serve_api.py"
    result = subprocess.run(
        [sys.executable, str(script), "--profile", "deployment"],
        check=False,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 2
    assert "Deployment is disabled" in result.stderr
