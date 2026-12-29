FROM python:3.13-slim

WORKDIR /app
COPY pyproject.toml .
COPY src/ src/
RUN pip install --no-cache-dir .

ENV BIND_ADDRESS=0.0.0.0 PORT=6789
EXPOSE 6789
USER 65532:65532
CMD ["python", "-m", "bim_reactions"]
