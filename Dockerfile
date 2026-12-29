FROM python:3.15.3-slim

WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
COPY LICENSE pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY src/ src/
RUN uv sync --locked --no-dev --no-editable
ENV PATH="/app/.venv/bin:${PATH}"

ENV BIND_ADDRESS=0.0.0.0 PORT=6789
EXPOSE 6789
USER 65532:65532
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-m", "bim_reactions.healthcheck"]
CMD ["python", "-m", "bim_reactions"]
