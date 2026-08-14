FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir . \
    && useradd --create-home callline \
    && mkdir -p /data && chown callline /data
USER callline
VOLUME ["/data"]
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -m callline --db /data/callline.db health || exit 1
ENTRYPOINT ["python", "-m", "callline"]
CMD ["--db", "/data/callline.db", "health"]
