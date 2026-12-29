# BIM reactions

Copy the example configuration, then set `MY_USERNAME` in `.env` to your rider username. Leave `RIDER_REACTIONS` as `{}` or add rider-specific reactions.

```sh
cp .env.example .env
docker compose up --build
```

Compose publishes port 6789. Set `PORT` to change both the service port and the published port. The image defaults to `BIND_ADDRESS=0.0.0.0` so Gunicorn can receive traffic through the published port.

To run from a source checkout, install the package with `python -m pip install .` and start it with `BIND_ADDRESS=127.0.0.1 python -m bim_reactions`. Outside Docker the default bind address is `172.17.0.1`.

Pushes and manual runs of the **Publish Docker image** workflow publish to `ghcr.io/<owner>/<repository>` with commit and branch or Git tag identifiers. Default-branch builds also publish `latest`.
