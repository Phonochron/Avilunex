"""Match the reference square Ultralytics letterbox and FP32 tensor."""

import numpy as np


def preprocess(image: np.ndarray, size: int) -> tuple[np.ndarray, float, tuple[int, int]]:
    import cv2

    height, width = image.shape[:2]
    ratio = min(size / height, size / width)
    target = round(width * ratio), round(height * ratio)
    if (width, height) != target:
        image = cv2.resize(image, target, interpolation=cv2.INTER_LINEAR)
    pad_x, pad_y = (size - target[0]) / 2, (size - target[1]) / 2
    left, top = round(pad_x - 0.1), round(pad_y - 0.1)
    image = cv2.copyMakeBorder(
        image,
        top,
        round(pad_y + 0.1),
        left,
        round(pad_x + 0.1),
        cv2.BORDER_CONSTANT,
        value=(114, 114, 114),
    )
    tensor = np.ascontiguousarray(image[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32)
    tensor /= np.float32(255)
    # Reference scale_boxes computes padding against the unrounded original dimensions.
    restoration = (
        round((size - width * ratio) / 2 - 0.1),
        round((size - height * ratio) / 2 - 0.1),
    )
    return tensor, ratio, restoration
