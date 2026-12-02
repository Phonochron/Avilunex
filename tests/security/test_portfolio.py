from io import BytesIO
from time import monotonic, sleep

from PIL import Image

ORIGIN = "https://testserver"
CODE = "test-only-demo-access-code"
HEADERS = {"Origin": ORIGIN, "X-Avilunex-CSRF": "1"}
DEMO = "/api/v1/demo"
IMAGE = "/api/v1/analyze/image"
VIDEO = "/api/v1/analyze/video"
COOKIE = "avilunex_demo"


def sign_in(client):
    response = client.post(DEMO, json={"code": CODE}, headers=HEADERS)
    assert response.status_code == 200
    return response


def upload_image(client):
    image = BytesIO()
    Image.new("RGB", (16, 16)).save(image, format="PNG")
    return client.post(IMAGE, files={"file": ("test.png", image.getvalue())}, headers=HEADERS)


def test_portfolio_sessions_csrf_and_revocation(api_factory, monkeypatch):
    from avilunex.api.security import sessions

    now = 0.0
    monkeypatch.setattr(sessions, "monotonic", lambda: now)
    with api_factory(demo=(ORIGIN, CODE)) as client:
        assert client.get("/api/v1/model").status_code == 200
        assert client.get("/api/v1/benchmarks").status_code == 200
        assert client.post(IMAGE, headers=HEADERS).status_code == 401
        assert client.post(DEMO, json={"code": CODE}).status_code == 403
        assert client.post(DEMO, headers=HEADERS, json={"code": "wrong"}).status_code == 401
        cookie = sign_in(client).headers["set-cookie"].lower()
        assert all(flag in cookie for flag in ("httponly", "secure", "samesite=strict", "path=/"))
        first = client.cookies[COOKIE]
        assert (
            client.post(IMAGE, headers=HEADERS | {"Origin": "https://other.test"}).status_code
            == 403
        )
        second = sign_in(client).cookies[COOKIE]
        assert second != first
        assert client.get(DEMO, headers={"Cookie": f"{COOKIE}={first}"}).json() == {
            "authenticated": False
        }
        assert client.delete(DEMO, headers=HEADERS).status_code == 200
        assert client.get(DEMO, headers={"Cookie": f"{COOKIE}={second}"}).json() == {
            "authenticated": False
        }
        sign_in(client)
        now = 1801.0
        assert client.post(IMAGE, headers=HEADERS).status_code == 401


def test_portfolio_job_isolation_and_ranges(api_factory, video_fixture):
    with api_factory(demo=(ORIGIN, CODE)) as client:
        sign_in(client)
        first = client.cookies[COOKIE]
        image = upload_image(client)
        assert image.status_code == 200, image.text
        image_id = image.json()["job_id"]
        image_path = f"/api/v1/jobs/{image_id}"
        image_artifact = f"{image_path}/artifacts/analysis.json"
        source = video_fixture()
        with source.open("rb") as file:
            response = client.post(
                VIDEO,
                files={"file": (source.name, file)},
                headers=HEADERS,
                data={"analysis_fps": "2", "export": "true"},
            )
        assert response.status_code == 202, response.text
        video_id = response.json()["id"]
        video_job = f"/api/v1/jobs/{video_id}"
        deadline = monotonic() + 10
        while client.get(video_job).json()["status"] in {"QUEUED", "RUNNING"}:
            assert monotonic() < deadline
            sleep(0.05)
        result = client.get(f"{video_job}/result")
        assert result.status_code == 200
        artifact = result.json()["artifact_urls"]["annotated_video"]
        assert client.get(artifact, headers={"Range": "bytes=0-3"}).status_code == 206
        assert client.get(artifact).headers["cache-control"] == "private, no-store"
        assert client.get(image_artifact).status_code == 200
        legacy_id = "b" * 32
        client.app.state.jobs.repo.create(legacy_id, "image", "SUCCEEDED")
        assert client.get(f"/api/v1/jobs/{legacy_id}").status_code == 404
        client.cookies.clear()
        sign_in(client)
        assert client.cookies[COOKIE] != first
        for job in (image_path, video_job):
            assert client.get(job).status_code == 404
            assert client.get(f"{job}/result").status_code == 404
            assert client.post(f"{job}/cancel", headers=HEADERS).status_code == 404
        assert client.get(artifact).status_code == 404
        assert client.get(artifact, headers={"Range": "bytes=0-3"}).status_code == 404
        assert client.get(image_artifact, headers={"Range": "bytes=0-3"}).status_code == 404


def test_portfolio_rate_limits_and_upload_limits(api_factory):
    with api_factory(demo=(ORIGIN, CODE)) as client:
        sign_in(client)
        assert (
            client.post(
                IMAGE,
                files={"file": ("large.jpg", b"test")},
                headers=HEADERS | {"Content-Length": "5065537"},
            ).status_code
            == 413
        )
        assert (
            client.post(
                VIDEO,
                files={"file": ("large.mp4", b"test")},
                headers=HEADERS | {"Content-Length": "25065537"},
            ).status_code
            == 413
        )
        assert (
            client.post(
                VIDEO,
                files={"file": ("sample.mp4", b"test")},
                headers=HEADERS,
                data={"analysis_fps": "5"},
            ).status_code
            == 422
        )
        for _ in range(9):
            assert upload_image(client).status_code == 200
        for path in (IMAGE, VIDEO):
            response = client.post(path, headers=HEADERS)
            assert response.status_code == 429
            assert int(response.headers["retry-after"]) > 0
        for _ in range(7):
            assert client.post(DEMO, json={"code": "wrong"}, headers=HEADERS).status_code == 401
        assert client.post(DEMO, json={"code": "wrong"}, headers=HEADERS).status_code == 429


def test_global_quota_survives_session_rotation(api_factory):
    with api_factory(demo=(ORIGIN, CODE)) as client:
        for _ in range(4):
            sign_in(client)
            for _ in range(10):
                assert client.post(IMAGE, headers=HEADERS).status_code == 415
            for _ in range(2):
                assert client.post(VIDEO, headers=HEADERS).status_code == 415
        sign_in(client)
        for path in (IMAGE, VIDEO):
            response = client.post(path, headers=HEADERS)
            assert response.status_code == 429
            assert int(response.headers["retry-after"]) > 0


def test_active_video_and_periodic_retention(api_factory, video_fixture, monkeypatch):
    from threading import Event

    from avilunex.api.services import job_service

    processing = Event()
    release = Event()
    normal_run = job_service.Jobs._run_video

    def blocked_run(jobs, *args):
        processing.set()
        assert release.wait(timeout=10)
        normal_run(jobs, *args)

    monkeypatch.setattr(job_service.Jobs, "_run_video", blocked_run)
    with api_factory(
        demo=(ORIGIN, CODE), retention_seconds=1, cleanup_interval_seconds=1
    ) as client:
        sign_in(client)
        source = video_fixture().read_bytes()
        try:
            first = client.post(VIDEO, headers=HEADERS, files={"file": ("test.mp4", source)})
            assert first.status_code == 202
            path = first.json()["status_url"]
            assert processing.wait(timeout=5)
            sleep(1.1)
            assert client.get(path).json()["status"] == "RUNNING"
            second = client.post(VIDEO, headers=HEADERS, files={"file": ("test.mp4", source)})
            assert second.status_code == 429
            assert second.headers["retry-after"] == "5"
        finally:
            release.set()
        deadline = monotonic() + 6
        while client.get(path).status_code != 404:
            assert monotonic() < deadline
            sleep(0.05)
