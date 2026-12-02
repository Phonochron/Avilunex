import io
from time import time

from PIL import Image

from avilunex.api.storage.job_repository import JobRepository


def test_completed_artifacts_expire_on_next_submission(api_factory):
    buffer = io.BytesIO()
    Image.new("RGB", (16, 16)).save(buffer, format="PNG")
    files = {"file": ("image.png", buffer.getvalue())}
    with api_factory(retention_seconds=60) as client:
        result = client.post("/api/v1/analyze/image", files=files, data={"visualize": "true"})
        assert result.status_code == 200
        body = result.json()
        artifact = body["artifact_urls"]["annotated.jpg"]
        assert client.get(artifact).status_code == 200
        repository = client.app.state.jobs.repo
        with repository.connection() as db:
            db.execute("UPDATE jobs SET updated_at=? WHERE id=?", (time() - 120, body["job_id"]))
        assert client.post("/api/v1/analyze/image", files=files).status_code == 200
        assert client.get(artifact).status_code == 404


def test_restart_removes_interrupted_upload(api_factory, tmp_path):
    root = tmp_path / "api"
    job = "a" * 32
    folder = root / job
    folder.mkdir(parents=True)
    upload = folder / "upload.mp4"
    upload.write_bytes(b"interrupted")
    JobRepository(root / "jobs.db").create(job, "video", "RUNNING")
    with api_factory() as client:
        state = client.get(f"/api/v1/jobs/{job}").json()
        assert (state["status"], state["reason"]) == ("FAILED", "restart_interrupted")
        assert not upload.exists()
