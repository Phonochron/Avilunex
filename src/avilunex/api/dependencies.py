"""Shared detector access and request dependencies."""

from threading import Lock
from typing import Annotated

import numpy as np
from fastapi import Depends, Request

from avilunex.analytics.engine import ImageDetector
from avilunex.api.errors import ApiError
from avilunex.api.services.job_service import Jobs


class LockedDetector:
    def __init__(self, detector: ImageDetector) -> None:
        self.detector = detector
        self.metadata = detector.metadata
        self.lock = Lock()

    def detect(self, image: np.ndarray):
        with self.lock:
            return self.detector.detect(image)


def get_jobs(request: Request) -> Jobs:
    jobs = request.app.state.jobs
    if jobs is None:
        raise ApiError(503, "Inference runtime unavailable")
    return jobs


JobService = Annotated[Jobs, Depends(get_jobs)]
