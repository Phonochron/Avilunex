from time import monotonic, sleep

from avilunex.video.decoder import Decoder


def wait_job(client, job):
    end = monotonic() + 5
    while monotonic() < end:
        result = client.get(job["status_url"]).json()
        if result["status"] not in {"QUEUED", "RUNNING"}:
            return result
        sleep(0.01)
    raise AssertionError("Job did not reach a terminal state")


def test_video_job_result_and_export(api_factory, video_fixture, tmp_path):
    with api_factory() as client:
        response = client.post(
            "/api/v1/analyze/video", files={"file": ("a.mp4", video_fixture().read_bytes())}
        )
        assert response.status_code == 202, response.text
        job = wait_job(client, response.json())
        assert job["status"] == "SUCCEEDED" and job["analyzed_frames"] == 4
        result = client.get(job["result_url"]).json()
        assert result["source"]["decoder_status"] == "EOF"
        data = client.get(result["artifact_urls"]["annotated_video"])
        assert data.status_code == 200
        output = tmp_path / "reopened.mp4"
        output.write_bytes(data.content)
        with Decoder(output) as decoder:
            assert sum(1 for _ in decoder) == 4 and decoder.status == "EOF"


def test_video_limits_and_validation(api_factory, video_fixture):
    with api_factory(max_frames=2) as client:
        url = "/api/v1/analyze/video"
        data = {"file": ("a.mp4", video_fixture().read_bytes())}
        assert client.post(url, files=data, data={"analysis_fps": "9"}).status_code == 422
        assert client.post(url, files={"file": ("a.mp4", b"unsupported")}).status_code == 415
        response = client.post(url, files=data, data={"export": "false"})
        job = wait_job(client, response.json())
        assert (job["status"], job["reason"]) == ("PARTIAL", "frame_limit")


def test_video_rejects_excessive_dimensions(api_factory, video_fixture):
    with api_factory(max_pixels=100) as client:
        response = client.post(
            "/api/v1/analyze/video", files={"file": ("a.mp4", video_fixture().read_bytes())}
        )
        assert response.status_code == 413


def test_video_duration_limit_preserves_partial_result(api_factory, video_fixture):
    with api_factory(max_video_seconds=0.8) as client:
        response = client.post(
            "/api/v1/analyze/video",
            files={"file": ("a.mp4", video_fixture().read_bytes())},
            data={"export": "false"},
        )
        assert response.status_code == 202
        job = wait_job(client, response.json())
        assert (job["status"], job["reason"]) == ("PARTIAL", "duration_limit")
        assert job["analyzed_frames"] > 0
        assert client.get(job["result_url"]).is_success
