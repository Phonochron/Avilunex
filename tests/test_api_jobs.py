from threading import Event

from test_api_videos import wait_job

from avilunex.api.storage.job_repository import JobRepository


def test_interrupted_jobs_do_not_resume(tmp_path):
    repo = JobRepository(tmp_path / "jobs.db")
    repo.create("one", "video", "QUEUED")
    repo.create("two", "video", "RUNNING")
    repo.recover()
    assert repo.get("one")["status"] == repo.get("two")["status"] == "FAILED"
    assert repo.get("two")["reason"] == "restart_interrupted"
    assert not repo.transition("one", "QUEUED", "RUNNING")


def test_bounded_queue_and_cooperative_cancel(api_factory, video_fixture):
    entered, resume = Event(), Event()

    class PausingDetector:
        def __init__(self):
            self.metadata = {"model_id": "test", "device": "cpu", "inference": {"max_det": 150}}

        def detect(self, _image):
            entered.set()
            assert resume.wait(5)
            return [], {"inference": 0.0}

    with api_factory(PausingDetector, queue_capacity=1) as client:
        try:
            url = "/api/v1/analyze/video"
            files = {"file": ("v.mp4", video_fixture().read_bytes())}
            first = client.post(url, files=files).json()
            assert entered.wait(5)
            second = client.post(url, files=files).json()
            assert client.post(url, files=files).status_code == 503
            assert client.post(second["status_url"] + "/cancel").json()["status"] == "CANCELLED"
            assert client.post(first["status_url"] + "/cancel").status_code == 200
        finally:
            resume.set()
        assert wait_job(client, first)["status"] == "CANCELLED"
        assert client.get(first["result_url"]).json()["stop_reason"] == "cancelled"


def test_failed_video_does_not_kill_worker(api_factory, video_fixture):
    class FailsFirst:
        def __init__(self):
            self.metadata = {"model_id": "test", "device": "cpu", "inference": {"max_det": 150}}
            self.calls = 0

        def detect(self, _image):
            self.calls += 1
            if self.calls <= 4:
                raise RuntimeError("private path")
            return [], {"inference": 0.0}

    with api_factory(FailsFirst) as client:
        url = "/api/v1/analyze/video"
        files = {"file": ("v.mp4", video_fixture().read_bytes())}
        failed = wait_job(client, client.post(url, files=files).json())
        assert failed["status"] == "FAILED"
        assert "private path" not in client.get(failed["result_url"]).text
        assert wait_job(client, client.post(url, files=files).json())["status"] == "SUCCEEDED"


def test_video_over_quota_keeps_rows_but_does_not_publish_export(
    api_factory, video_fixture, monkeypatch
):
    with api_factory() as client:
        store = client.app.state.jobs.store
        available = store.available

        def quota():
            return -1 if any(store.root.glob("*/output/annotated.mp4")) else available()

        monkeypatch.setattr(store, "available", quota)
        response = client.post(
            "/api/v1/analyze/video", files={"file": ("v.mp4", video_fixture().read_bytes())}
        )
        job = wait_job(client, response.json())
        assert (job["status"], job["reason"]) == ("PARTIAL", "storage_limit")
        result = client.get(job["result_url"]).json()
        assert result["export"] is None and "annotated_video" not in result["artifact_urls"]
        assert client.get(result["artifact_urls"]["frame_analytics"]).is_success
