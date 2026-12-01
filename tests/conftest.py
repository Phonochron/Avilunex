from pathlib import Path

import pytest


@pytest.fixture
def video_fixture(tmp_path):
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")

    def create(frames: int = 12, fps: float = 6) -> Path:
        path = tmp_path / f"fixture_{frames}.mp4"
        writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (64, 48))
        try:
            assert writer.isOpened(), "OpenCV mp4v encoder is required for the video tests"
            for i in range(frames):
                writer.write(np.full((48, 64, 3), 16 * i, dtype=np.uint8))
        finally:
            writer.release()
        return path

    return create
