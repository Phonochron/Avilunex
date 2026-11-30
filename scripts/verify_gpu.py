"""Verify CUDA in the project environment."""

import json
import shutil
import sys

import torch
import torchvision


def main() -> None:
    if not torch.cuda.is_available():
        raise SystemExit("CUDA unavailable in this Python environment")
    value = torch.tensor([2.0, 3.0], device="cuda", requires_grad=True)
    loss = value.square().sum()
    loss.backward()
    torch.cuda.synchronize()
    if value.grad.tolist() != [4.0, 6.0]:
        raise RuntimeError("Unexpected CUDA gradient")
    free, total = torch.cuda.mem_get_info()
    print(
        json.dumps(
            {
                "python": sys.executable,
                "torch": torch.__version__,
                "torchvision": torchvision.__version__,
                "cuda": torch.version.cuda,
                "cuda_available": True,
                "gpu": torch.cuda.get_device_name(0),
                "vram_free_bytes": free,
                "vram_total_bytes": total,
                "disk_free_bytes": shutil.disk_usage(".").free,
                "loss": loss.item(),
                "gradient": value.grad.tolist(),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
