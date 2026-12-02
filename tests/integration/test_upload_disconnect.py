import io

from PIL import Image


def test_disconnect_mid_upload_releases_capacity_and_leaves_no_job(api_factory):
    import anyio
    from starlette.requests import ClientDisconnect

    path = "/api/v1/analyze/image"
    scope = {
        "type": "http",
        "method": "POST",
        "path": path,
        "query_string": b"",
        "headers": [
            (b"host", b"testserver"),
            (b"content-type", b"multipart/form-data; boundary=fixture"),
        ],
    }

    async def disconnect(app):
        messages = iter(
            [
                {
                    "type": "http.request",
                    "body": b'--fixture\r\nContent-Disposition: form-data; name="file"; filename="input.png"\r\n\r\n',
                    "more_body": True,
                },
                {"type": "http.disconnect"},
            ]
        )

        async def receive():
            return next(messages)

        async def send(_message):
            pass

        try:
            await app(scope.copy(), receive, send)
        except ClientDisconnect:
            pass

    with api_factory() as client:
        for _ in range(3):
            anyio.run(disconnect, client.app)
        store = client.app.state.jobs.store
        assert not any(path.is_dir() for path in store.root.iterdir())
        image = io.BytesIO()
        Image.new("RGB", (16, 16)).save(image, format="PNG")
        response = client.post(path, files={"file": ("input.png", image.getvalue())})
        assert response.status_code == 200
