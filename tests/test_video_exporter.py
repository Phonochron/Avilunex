import pytest
from PIL import Image

from avilunex.video.exporter import VideoWriter


def test_mp4_is_reopened_and_verified(video_fixture, tmp_path):
    source = video_fixture()
    original = source.read_bytes()
    writer = VideoWriter(tmp_path / "annotated.mp4", 2.5)
    for index in range(3):
        writer.write(Image.new("RGB", (64, 48)), index / 2.5, index)
    exported = writer.close()
    assert exported["written_frames"] == exported["decoded_frames"] == 3
    assert exported["timing_fps"] == pytest.approx(2.5)
    assert writer.writer is None and source.read_bytes() == original


def test_export_refuses_existing_path(tmp_path):
    pytest.importorskip("cv2")
    output = tmp_path / "annotated.mp4"
    output.write_bytes(b"untouched")
    writer = VideoWriter(output, 2)
    with pytest.raises(FileExistsError):
        writer.write(Image.new("RGB", (64, 48)), 0, 0)
    assert output.read_bytes() == b"untouched"
