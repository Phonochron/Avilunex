"""Write an observational hardware report without installing ML frameworks."""

import ctypes
import importlib.util
import os
import platform
import shutil
import subprocess
from pathlib import Path


def command_output(args: list[str]) -> str | None:
    try:
        return subprocess.run(
            args, capture_output=True, text=True, timeout=10, check=True
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def memory_bytes() -> int | None:
    if os.name != "nt":
        return None

    class MemoryStatus(ctypes.Structure):
        _fields_ = [
            ("length", ctypes.c_ulong),
            ("load", ctypes.c_ulong),
            ("total_phys", ctypes.c_ulonglong),
            ("available_phys", ctypes.c_ulonglong),
            ("total_page", ctypes.c_ulonglong),
            ("available_page", ctypes.c_ulonglong),
            ("total_virtual", ctypes.c_ulonglong),
            ("available_virtual", ctypes.c_ulonglong),
            ("available_extended", ctypes.c_ulonglong),
        ]

    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    return (
        status.total_phys
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
        else None
    )


def cpu_model() -> str:
    if os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            ) as key:
                return str(winreg.QueryValueEx(key, "ProcessorNameString")[0]).strip()
        except OSError:
            pass
    return platform.processor() or "Unknown"


def main() -> None:
    gpu = command_output(
        ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"]
    )
    smi = command_output(["nvidia-smi"]) if gpu else None
    cuda_line = next(
        (line.strip() for line in (smi or "").splitlines() if "CUDA Version" in line), "Unknown"
    )
    total_ram = memory_bytes()
    disk_free = shutil.disk_usage(Path.cwd()).free
    cuda = "Unknown (PyTorch not installed)"
    torch_version = "Unknown (PyTorch not installed)"
    gpu_runtime = "Not tested"
    tensor_result = "Not tested"
    if importlib.util.find_spec("torch"):
        try:
            import torch

            torch_version = f"{torch.__version__}; build CUDA: {torch.version.cuda or 'none'}"
            cuda = str(torch.cuda.is_available())
            if cuda == "True":
                gpu_runtime = torch.cuda.get_device_name(0)
                tensor_result = str((torch.tensor([1.0, 2.0], device="cuda") * 2).cpu().tolist())
        except (RuntimeError, AttributeError) as error:
            cuda = f"Unknown (PyTorch check failed: {type(error).__name__})"
    lines = [
        "# Environment report",
        "",
        f"- OS: {platform.platform()}",
        f"- Python: {platform.python_version()}",
        f"- CPU: {cpu_model()}",
        f"- Available logical cores: {len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count() or 'Unknown'}",
        f"- Physical RAM: {f'{total_ram / 1024**3:.2f} GiB' if total_ram else 'Unknown'}",
        f"- NVIDIA GPU, VRAM and driver: {gpu or 'Unknown (nvidia-smi unavailable or failed)'}",
        f"- NVIDIA driver reported CUDA capability: {cuda_line}",
        f"- CUDA toolkit (nvcc): {command_output(['nvcc', '--version']) or 'Unknown'}",
        f"- PyTorch: {torch_version}",
        f"- PyTorch CUDA availability: {cuda}",
        f"- PyTorch CUDA GPU: {gpu_runtime}",
        f"- Small CUDA tensor operation (expected [2.0, 4.0]): {tensor_result}",
        f"- Free disk space on project volume: {disk_free / 1024**3:.2f} GiB",
        "",
        "The driver-reported CUDA version is not proof of an installed toolkit or training readiness.",
        "A tensor operation does not verify model training; repeat runtime checks in the Phase 2 environment.",
        "For future experiments, start with a modest baseline and batch size, monitor VRAM, and adjust using measured results.",
    ]
    report = "\n".join(lines) + "\n"
    Path("reports/environment_report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
