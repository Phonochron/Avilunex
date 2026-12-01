import numpy as np
import pytest

from avilunex.inference.backend import create_detector
from avilunex.inference.preprocessing import preprocess


def test_letterbox_matches_reference():
    pytest.importorskip("cv2")
    pytest.importorskip("ultralytics")
    from ultralytics.data.augment import LetterBox

    source = np.random.default_rng(42).integers(0, 256, (117, 293, 3), dtype=np.uint8)
    encoded, _, _ = preprocess(source, 640)
    expected = LetterBox(new_shape=(640, 640), auto=False)(image=source)
    expected = expected[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255
    np.testing.assert_array_equal(encoded, expected)
    assert encoded.flags.c_contiguous


def test_factory_rejects_unknown_runtime():
    with pytest.raises(ValueError):
        create_detector("unsafe", "auto")
