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


@pytest.fixture
def api_factory(tmp_path):
    pytest.importorskip("httpx")
    pytest.importorskip("fastapi")
    pytest.importorskip("cv2")
    from fastapi.testclient import TestClient

    from avilunex.api.main import create_app
    from avilunex.api.settings import Settings

    class EmptyDetector:
        def __init__(self):
            self.metadata = {"model_id": "test", "device": "cpu", "inference": {"max_det": 150}}

        def detect(self, _):
            return [], {"inference": 0.0}

    def create(detector=EmptyDetector, *, demo=None, **overrides):
        settings = Settings.load("portfolio" if demo else "local").model_copy(
            update={"storage": tmp_path / "api", **overrides}
        )
        return TestClient(
            create_app(settings, detector, demo=demo),
            base_url=demo[0] if demo else "http://testserver",
            raise_server_exceptions=False,
        )

    return create
