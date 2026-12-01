import numpy as np
import pytest

from avilunex.analytics.density import density
from avilunex.analytics.schemas import Settings
from avilunex.inference.result_adapter import adapt


def test_empty_density():
    pytest.importorskip("cv2")
    raw, normalized, meta = density([], 800, 400, Settings())
    assert raw.shape == (128, 256)
    assert not raw.any() and not normalized.any() and meta["mass"] == 0


def test_density_boundary_and_duplicate_mass():
    pytest.importorskip("cv2")
    items = adapt([(0, 0, 2, 2, 1, 0)] * 3, 800, 400, {0: "Chicken"})
    raw, normalized, _ = density(items, 800, 400, Settings())
    assert raw.sum() == pytest.approx(3)
    assert np.isfinite(normalized).all() and normalized.max() == 1
    assert np.unravel_index(raw.argmax(), raw.shape) == (0, 0)
