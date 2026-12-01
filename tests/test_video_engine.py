import json

import pytest

from avilunex.analytics.engine import Engine
from avilunex.analytics.schemas import Settings
from avilunex.inference.result_adapter import adapt
from avilunex.video.engine import VideoEngine
from avilunex.video.schemas import VideoSettings


class FixtureDetector:
    def __init__(self, failure=None):
        self.metadata = {"model_id": "mock", "device": "cpu", "inference": {"max_det": 150}}
        self.calls = 0
        self.failure = failure

    def detect(self, image):
        self.calls += 1
        if self.calls == 2 and self.failure:
            raise self.failure("fixture failure")
        height, width = image.shape[:2]
        return adapt([(0, 0, 4, 4, 0.8, 0)], width, height, {0: "Chicken"}), {"inference": 0.0}


@pytest.mark.parametrize(
    ("error", "status", "indices"),
    [
        (None, "OK", [0, 3, 6, 9]),
        (RuntimeError, "PARTIAL", [0, 3, 6, 9]),
        (KeyboardInterrupt, "PARTIAL", [0]),
    ],
)
def test_streamed_results_and_partial_status(video_fixture, tmp_path, error, status, indices):
    engine = VideoEngine(Engine(FixtureDetector(error), Settings()), VideoSettings())
    folder = tmp_path / "result"
    source = video_fixture()
    result = engine.analyze(source, folder)
    assert result["status"] == status
    rows = [
        json.loads(line) for line in (folder / "frame_analytics.jsonl").read_text().splitlines()
    ]
    assert [row["frame_index"] for row in rows] == indices
    for row in rows:
        if row["status"] == "OK":
            assert row["visible_count"] == row["grid"]["total"] == 1
        else:
            assert row["visible_count"] is None
    with pytest.raises(FileExistsError):
        engine.analyze(source, folder)
    if error is KeyboardInterrupt:
        assert result["stop_reason"] == "interrupted"
    if error is RuntimeError:
        assert result["counting"]["failed_frames"] == 1


def test_frame_limit_is_explicit(video_fixture, tmp_path):
    engine = VideoEngine(Engine(FixtureDetector(), Settings()), VideoSettings())
    result = engine.analyze(video_fixture(), tmp_path / "limited", max_frames=1)
    assert (result["status"], result["stop_reason"], result["analyzed_frames"]) == (
        "OK",
        "frame_limit",
        1,
    )


def test_video_config_cannot_override_frozen_thresholds():
    with pytest.raises(TypeError):
        VideoSettings(confidence=0.9)
