import pytest

from bim_reactions.app import create_app


@pytest.fixture
def client():
    return create_app("rider_01", {}).test_client()


@pytest.mark.parametrize(
    ("path", "body", "media_type", "expected_status", "expected_error"),
    [
        ("/unknown", b"", "text/plain", 404, "Unknown endpoint"),
        ("/text", b"{}", "application/problem+json", 415, "Expected application/json"),
        ("/text", b"{}", "application/json", 400, "Expected text and username strings"),
        (
            "/image?keyword=bimride",
            b"{}",
            "text/plain",
            415,
            "Expected application/json",
        ),
        (
            "/image",
            b"null",
            "application/json",
            400,
            "Expected exactly one keyword query parameter",
        ),
        (
            "/image",
            b"{",
            "application/json",
            400,
            "Expected exactly one keyword query parameter",
        ),
        (
            "/image?keyword=x&keyword=y",
            b"null",
            "application/json",
            400,
            "Expected exactly one keyword query parameter",
        ),
    ],
)
def test_request_errors(
    client, path, body, media_type, expected_status, expected_error
):
    response = client.post(path, data=body, content_type=media_type)
    assert response.status_code == expected_status
    assert response.content_type == "application/json; charset=utf-8"
    assert response.json == {"error": expected_error}


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/image?keyword=", b"{"),
        ("/image?keyword=bimride", b'{"vehicles":'),
        ("/image?keyword=x", b"NaN"),
        ("/image?keyword=x", b'"\xff"'),
    ],
)
def test_unreadable_image_json(client, path, body):
    response = client.post(path, data=body, content_type="application/json")
    assert response.status_code == 200
    assert response.json == []


@pytest.mark.parametrize("path", ["/text", "/image?keyword=bimride"])
@pytest.mark.parametrize("length", ["", "-1", "invalid"])
def test_invalid_content_length(client, path, length):
    response = client.post(
        path,
        content_type="application/json",
        environ_overrides={"CONTENT_LENGTH": length},
    )
    assert response.status_code == 400
    assert response.json == {"error": "Invalid or missing Content-Length"}


def test_incomplete_body(client):
    response = client.post(
        "/text",
        content_type="application/json",
        data=b"{}",
        environ_overrides={"CONTENT_LENGTH": "4"},
    )
    assert response.status_code == 400
    assert response.json == {"error": "Invalid JSON"}


def test_image_body_limit(client):
    body = b"null".ljust(2 * 1024 * 1024)
    url = "/image?keyword=unknown"
    response = client.post(url, data=body, content_type="application/json")
    assert response.status_code == 200
    assert response.json == []
    response = client.post(url, data=body + b" ", content_type="application/json")
    assert response.status_code == 413
    assert response.json == {"error": "Request body is too large"}


@pytest.mark.parametrize("path", ["/text", "/image?keyword=bimride"])
@pytest.mark.parametrize("method", ["GET", "OPTIONS"])
def test_unsupported_method(client, path, method):
    assert client.open(path, method=method).status_code == 501
