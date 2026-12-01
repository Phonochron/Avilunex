import io

from PIL import Image


def png(width=12, height=12):
    data = io.BytesIO()
    Image.new("RGB", (width, height)).save(data, format="PNG")
    return data.getvalue()


def test_image_and_completed_artifacts(api_factory):
    with api_factory() as client:
        assert client.get("/health").json()["status"] == "ok"
        assert client.get("/ready").json()["status"] == "ready"
        assert client.get("/api/v1/model").json()["model_id"] == "test"
        assert client.get("/api/v1/benchmarks").json()["phase3"]["split"] == "val"
        response = client.post(
            "/api/v1/analyze/image", files={"file": ("fake.jpg", png())}, data={"visualize": "true"}
        )
        assert response.status_code == 200, response.text
        value = response.json()
        assert value["exif_orientation"] == 1
        assert value["counting"]["visible_count"] == value["grid"]["total"] == 0
        assert client.get(value["artifact_urls"]["annotated.jpg"]).status_code == 200
        assert (
            client.get(f"/api/v1/jobs/{value['job_id']}/result").json()["job_status"] == "SUCCEEDED"
        )


def test_image_media_and_dimension_validation(api_factory):
    with api_factory(max_pixels=100) as client:
        url = "/api/v1/analyze/image"
        assert client.post(url, files={"file": ("a.png", b"corrupt")}).status_code == 422
        assert client.post(url, files={"file": ("a.png", png())}).status_code == 413
        data = io.BytesIO()
        Image.new("RGB", (8, 8)).save(data, format="BMP")
        assert client.post(url, files={"file": ("a.png", data.getvalue())}).status_code == 415


def test_startup_error_is_not_exposed(api_factory):
    def failed():
        raise RuntimeError("C:/private/secret")

    with api_factory(failed) as client:
        assert client.get("/health").status_code == 200
        response = client.get("/ready")
        assert response.status_code == 503 and "private" not in response.text
