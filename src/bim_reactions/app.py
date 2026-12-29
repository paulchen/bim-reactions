import json

from flask import Flask, Response, abort, request
from werkzeug.exceptions import (
    BadRequest,
    ClientDisconnected,
)
from werkzeug.exceptions import NotImplemented as MethodNotImplemented

from .reactions.ride import reactions_for
from .reactions.text import text_reactions_for


class InvalidJSON(BadRequest):
    description = "Invalid JSON"


def reject_non_json_constant(value):
    raise ValueError(f"{value} is not a JSON constant")


def read_payload():
    if request.mimetype != "application/json":
        abort(415, description="Expected application/json")

    try:
        length = int(request.headers.get("Content-Length", ""))
    except ValueError:
        abort(400, description="Invalid or missing Content-Length")
    if length < 0:
        abort(400, description="Invalid or missing Content-Length")

    try:
        body = request.stream.read(length)
        if len(body) != length:
            raise ValueError("Incomplete request body")
        return json.loads(body.decode("utf-8"), parse_constant=reject_non_json_constant)
    except (ValueError, RecursionError, ClientDisconnected):
        raise InvalidJSON()


def json_response(payload, status=200):
    return Response(
        json.dumps(payload),
        status=status,
        content_type="application/json; charset=utf-8",
    )


def create_app(my_username: str, rider_reactions: dict[str, str]) -> Flask:
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
    app.url_map.merge_slashes = False

    @app.before_request
    def require_post():
        if request.method != "POST":
            raise MethodNotImplemented(
                description=f"Unsupported method ({request.method!r})"
            )

    @app.errorhandler(400)
    @app.errorhandler(415)
    def invalid_request(error):
        return json_response({"error": error.description}, error.code)

    @app.errorhandler(413)
    def body_too_large(error):
        return json_response({"error": "Request body is too large"}, 413)

    @app.errorhandler(404)
    def unknown_endpoint(error):
        return json_response({"error": "Unknown endpoint"}, 404)

    @app.post("/image")
    def image():
        keywords = request.args.getlist("keyword")
        if len(keywords) != 1:
            abort(400, description="Expected exactly one keyword query parameter")
        try:
            payload = read_payload()
        except InvalidJSON:
            return json_response([])
        return json_response(
            reactions_for(keywords[0], payload, my_username, rider_reactions)
        )

    @app.post("/text")
    def text():
        payload = read_payload()
        if not isinstance(payload, dict) or not all(
            isinstance(payload.get(field), str) for field in ("text", "username")
        ):
            abort(400, description="Expected text and username strings")
        return json_response(text_reactions_for(payload["text"], my_username))

    return app
