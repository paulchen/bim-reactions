# BIM reactions

BIM reactions supplies emoji reactions for public transport ride logs and chat messages. When a rider runs the `!bimride` command, [RavuAlHemio/rocketbot](https://github.com/RavuAlHemio/rocketbot) produces a PNG containing the ride metadata. [kotlin-rocket-bot](https://github.com/paulchen/kotlin-rocket-bot) sends the service message text or the ride metadata extracted from that PNG. The service returns a JSON array of reaction names for the bot to add to the message. An empty array (`[]`) means there is no reaction to add.

## Quick start

From the repository root, start the service with Docker Compose.

```sh
cp .env.example .env
# Edit .env and set MY_USERNAME to your rider username.
docker compose up --build
```

In a second terminal, send a text message to the running service.

```sh
curl -sS http://localhost:6789/text \
  -H 'Content-Type: application/json' \
  -d '{"username":"alice","text":"sooo"}'
# Expected: ["turbowhitedrops"]
```

For a ride, send the JSON value of the PNG’s `bimride` text entry. Try the checked-in sample from the repository root.

```sh
curl -sS 'http://localhost:6789/image?keyword=bimride' \
  -H 'Content-Type: application/json' \
  --data-binary @tests/fixtures/rides/20263.json
# Expected: ["tada", "panda"]
```

## Connect the bot

Set `plugins.reaction.reactionsEndpoint` in the bot’s YAML configuration to the service’s base URL. The bot appends the endpoint path. For a bot process running directly on the same host as the Compose service, use the following [bot configuration](https://github.com/paulchen/kotlin-rocket-bot/blob/b62e1d031f131417cf429c826e639cde99813178/kotlin-rocket-bot.yaml.sample#L49-L51).

```yaml
plugins:
  reaction:
    reactionsEndpoint: "http://127.0.0.1:6789"
```

If both services share a Compose network, use `http://bim-reactions:6789` instead. Inside the bot container, `localhost` refers to the bot container itself. Adjust the port if you changed `PORT`.

## Service configuration

| Variable | Meaning |
| --- | --- |
| `MY_USERNAME` | Required, nonblank rider username. Ownership and fixed-coupling reactions use it to identify your rides. |
| `RIDER_REACTIONS` | Required JSON object mapping previous owners to reaction names. Use `{}` for no overrides. With `RIDER_REACTIONS='{"bob":"wave"}'` in `.env`, a takeover from Bob (rider username `bob`) gets `wave` if Bob is another rider. |
| `PORT` | Defaults to `6789`. Compose uses this for both the published host port and the service port. |
| `BIND_ADDRESS` | Gunicorn’s listening address. Defaults to `0.0.0.0` inside the image and `172.17.0.1` when running from source without an override. |

Compose builds the image locally and publishes the port on all host interfaces by default. To limit access to the local host, change the port mapping in [compose.yml](compose.yml) to `"127.0.0.1:${PORT:-6789}:${PORT:-6789}"`. Keep the listener inside the container on `0.0.0.0`.

### Run the published image

For a local instance using the published image and the default port, supply the two required settings directly.

```sh
docker run --rm -p 127.0.0.1:6789:6789 \
  -e MY_USERNAME=alice -e RIDER_REACTIONS='{}' \
  ghcr.io/paulchen/bim-reactions:latest
```

Replace `alice` with your rider username. The **Publish Docker image** workflow publishes commit and branch or Git tag identifiers on pushes and manual runs. Default-branch builds also publish `latest`.

### Run from source

Install uv and use Python 3.15 or later. Prepare `.env` as in the quick start, then run the service on the loopback interface.

```sh
uv sync --locked
BIND_ADDRESS=127.0.0.1 uv run --env-file .env python -m bim_reactions
```

## API and reaction rules

Both endpoints accept `POST` requests with `Content-Type: application/json`, a valid `Content-Length`, and a body of at most 2 MiB. The curl examples set the length automatically. Use the text example above to check a running instance. Opening the base URL in a browser sends an unsupported `GET`. The [OpenAPI contract](openapi/reactions.yaml) describes both payloads and the response format.

- **`/text`** requires string fields `text` and `username`. Achievement messages containing `unlocked *` get `tada`. Fixed-coupling announcements can get different reactions depending on the owner’s username. See the [text rules](src/bim_reactions/reactions/text.py).
- **`/image`** requires exactly one `keyword` query parameter. Only `bimride` triggers ride reactions. The ownership reaction comes first, followed by any vehicle-specific reactions. For example, a rider who retains ownership and rides the vehicle again less than 24 hours after their previous ride gets `repeat_one`. See the [ownership rules](src/bim_reactions/reactions/ride.py) and [vehicle rules](src/bim_reactions/reactions/vehicle.py).

When diagnosing a request, check the status as well as the response body. A wrong content type returns `415`, an oversized body returns `413`, and a missing or invalid content length returns `400`. Malformed JSON returns `400` on `/text`. On `/image`, malformed JSON, unusable ride data, and unrecognized keywords can all produce `200` with `[]`.

## Development

For a new ride example, add `tests/fixtures/rides/<ride_id>.json` and record the expected ordered reaction list under the same ID in [expected_reactions.json](tests/fixtures/expected_reactions.json). The [image endpoint tests](tests/test_image_endpoint.py) run every fixture with `rider_01` as the configured user and a `turbowhitedrops` override for `rider_02`. For text rules, add a case to the [text endpoint tests](tests/test_text_endpoint.py). For upstream API changes, follow the [contract update instructions](openapi/README.md).

Run the same checks that CI runs before publishing an image.

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

## Licence

BIM reactions is licensed under the [GNU General Public License](LICENSE), version 3 or (at your option) any later version published by the Free Software Foundation.
