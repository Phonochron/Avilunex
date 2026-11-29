"""Report interpreter, OS and optional PyTorch runtime capabilities."""

import json
import platform
import sys


def environment_report():
    """Return the environment information available to this interpreter."""
    report = {
        "python": platform.python_version(),
        "executable": sys.executable,
        "platform": platform.platform(),
        "pytorch": None,
        "cuda_available": None,
    }
    try:
        import torch
    except ModuleNotFoundError as error:
        if error.name == "torch":
            report["pytorch_status"] = "not installed"
        else:
            report["pytorch_status"] = f"import failed: {error}"
    except (ImportError, OSError, RuntimeError) as error:
        report["pytorch_status"] = f"import failed: {error}"
    else:
        report["pytorch"] = torch.__version__
        try:
            report["cuda_available"] = torch.cuda.is_available()
            if report["cuda_available"]:
                report["cuda_devices"] = [
                    torch.cuda.get_device_name(index)
                    for index in range(torch.cuda.device_count())
                ]
        except (RuntimeError, OSError) as error:
            report["cuda_error"] = str(error)
    return report


if __name__ == "__main__":
    print(json.dumps(environment_report(), indent=2))
