"""Instrument the existing PyTorch reference detector."""

from avilunex.inference.detector import Detector


class PyTorchBackend(Detector):
    def __init__(self, device: str, threads: int) -> None:
        import torch

        torch.set_num_threads(threads)
        super().__init__(device)
        self.metadata.update(backend="pytorch", threads=threads, provider=self.device)
