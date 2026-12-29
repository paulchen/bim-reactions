import json
import os
import sys

from gunicorn.app.base import BaseApplication

from .app import create_app


def parse_rider_reactions(value):
    try:
        mapping = json.loads(value)
    except ValueError as exc:
        raise ValueError("expected a JSON object mapping riders to reactions") from exc
    if not isinstance(mapping, dict) or not all(
        rider.strip() and isinstance(reaction, str) and reaction.strip()
        for rider, reaction in mapping.items()
    ):
        raise ValueError(
            "rider names and reactions must be non-blank strings in a JSON object"
        )
    return mapping


class ReactionServer(BaseApplication):
    def __init__(self, app, bind):
        self.bind = bind
        self.app = app
        super().__init__()

    def load_config(self):
        self.cfg.set("bind", self.bind)

    def load(self):
        return self.app


def main():
    if sys.argv[1:]:
        raise SystemExit(
            "Configure the service with environment variables instead of arguments."
        )

    username = os.environ.get("MY_USERNAME", "")
    if not username.strip():
        raise SystemExit("MY_USERNAME must be set to a non-blank username.")
    reactions = os.environ.get("RIDER_REACTIONS")
    if reactions is None:
        raise SystemExit("RIDER_REACTIONS must be set to a JSON object.")
    try:
        mapping = parse_rider_reactions(reactions)
    except ValueError as exc:
        raise SystemExit(f"RIDER_REACTIONS: {exc}") from exc

    address = os.environ.get("BIND_ADDRESS", "172.17.0.1").strip()
    if not address:
        raise SystemExit("BIND_ADDRESS must be a hostname or IP address.")
    if ":" in address and not address.startswith("["):
        address = f"[{address}]"
    try:
        port = int(os.environ.get("PORT", "6789"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise SystemExit("PORT must be an integer from 1 to 65535.") from None

    ReactionServer(create_app(username, mapping), f"{address}:{port}").run()


if __name__ == "__main__":
    main()
