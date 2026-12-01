import io

import pytest


def test_upload_sizes_and_prohibited_origins(api_factory):
    with api_factory(max_image_bytes=100) as client:
        url = "/api/v1/analyze/image"
        oversized = client.post(url, files={"file": ("a.png", b"a" * 101)})
        assert oversized.status_code == 413
        assert client.post(url, files={"file": ("a.png", b"a" * 70000)}).status_code == 413

        def chunks():
            yield b'--x\r\nContent-Disposition: form-data; name="file"; filename="a.png"\r\n\r\n'
            yield b"a" * 70000

        response = client.post(
            url, content=chunks(), headers={"content-type": "multipart/form-data; boundary=x"}
        )
        assert response.status_code == 413, response.text
        assert client.post(url, headers={"origin": "https://unknown.example"}).status_code == 403
        allowed = client.get("/health", headers={"origin": "http://localhost:3000"})
        assert allowed.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_result_paths_and_quota(api_factory, tmp_path):
    from avilunex.api.errors import ApiError
    from avilunex.api.storage.artifact_store import ArtifactStore

    with api_factory() as client:
        assert client.get("/api/v1/jobs/" + "0" * 32).status_code == 404
        assert client.get("/api/v1/jobs/%2e%2e/artifacts/jobs.db").status_code == 404
    store = ArtifactStore(tmp_path / "store", 2)
    with pytest.raises(ApiError) as error:
        store.upload("a" * 32, io.BytesIO(b"123"), "upload.mp4", 5)
    assert error.value.status_code == 507
    with pytest.raises(ApiError):
        store.artifact("a" * 32, "../jobs.db")


def test_artifact_symlink_escape(tmp_path):
    pytest.importorskip("fastapi")
    from avilunex.api.errors import ApiError
    from avilunex.api.storage.artifact_store import ArtifactStore

    store = ArtifactStore(tmp_path / "store", 100)
    job = "b" * 32
    output = store.folder(job) / "output"
    output.mkdir(parents=True)
    outside = tmp_path / "private.json"
    outside.write_text('{"private": true}')
    try:
        (output / "analysis.json").symlink_to(outside)
    except OSError:
        pytest.skip("Creating a symlink requires OS permission")
    with pytest.raises(ApiError) as error:
        store.artifact(job, "analysis.json")
    assert error.value.status_code == 404
