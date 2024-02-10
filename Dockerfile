FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md uv.lock ./
COPY src ./src
RUN pip install --no-cache-dir uv \
    && pip install -e . --no-dev \
    && useradd --create-home callline \
    && mkdir -p /data && chown callline /data
USER callline
VOLUME ["/data"]
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD uv run --no-sync callline --db /data/callline.db health || exit 1
ENTRYPOINT ["uv", "run", "--no-sync", "callline"]
CMD ["--db", "/data/callline.db", "health"]
