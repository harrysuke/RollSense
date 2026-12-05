# RollSense API — FastAPI + SQLite (system of record).
# The DB seeds itself on first start (initialize() is idempotent), so no
# database file is shipped in the image; mount a volume at /app/data to
# persist it across restarts.

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ROLLSENSE_DB=/app/data/rollsense.db

WORKDIR /app

COPY apps/api/requirements.txt apps/api/requirements.txt
RUN pip install --no-cache-dir -r apps/api/requirements.txt

COPY schema.sql schema.sql
COPY apps/api/ apps/api/

# Run as an unprivileged user; /app/data is the only writable path.
RUN useradd --system --create-home appuser \
    && mkdir -p /app/data \
    && chown -R appuser:appuser /app/data
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).status == 200 else 1)"]

WORKDIR /app/apps/api
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
