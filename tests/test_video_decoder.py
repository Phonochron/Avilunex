import pytest

from avilunex.video.decoder import Decoder


@pytest.mark.parametrize("length", [1, 12])
def test_video_decode_and_release(video_fixture, length):
    path = video_fixture(length, 7.5)
    with Decoder(path) as decoder:
        frames = list(decoder)
        meta = decoder.metadata()
    assert not decoder.capture.isOpened()
    assert [frame.index for frame in frames] == list(range(length))
    assert meta["decoded_frames"] == length and meta["decoder_status"] == "EOF"
    assert meta["source_fps"] == pytest.approx(7.5)
    assert (meta["width"], meta["height"]) == (64, 48)
    assert [frame.timestamp for frame in frames] == pytest.approx(
        [i / 7.5 for i in range(length)], abs=0.002
    )


def test_invalid_and_missing_video(tmp_path):
    pytest.importorskip("cv2")
    missing = tmp_path / "missing.mp4"
    with pytest.raises(FileNotFoundError), Decoder(missing):
        pass
    missing.write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="Cannot open"), Decoder(missing):
        pass


def test_bad_fps_timestamp_fallback_and_short_read(monkeypatch, tmp_path):
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")

    class Capture:
        def __init__(self, _):
            self.reads = 0

        def isOpened(self):
            return True

        def getBackendName(self):
            return "fixture"

        def get(self, prop):
            return 4.0 if prop == cv2.CAP_PROP_FRAME_COUNT else 0.0

        def read(self):
            self.reads += 1
            return self.reads <= 2, np.zeros((4, 6, 3), np.uint8)

        def release(self):
            self.released = True

    monkeypatch.setattr(cv2, "VideoCapture", Capture)
    path = tmp_path / "fixture.mp4"
    path.touch()
    with pytest.raises(ValueError, match="fallback-fps"), Decoder(path):
        pass
    with Decoder(path, 8) as decoder:
        frames = list(decoder)
    assert decoder.capture.released
    assert [item.timestamp for item in frames] == [0.0, 0.125]
    assert frames[-1].provenance == "estimated_from_fps"
    assert decoder.status == "SHORT_READ"
