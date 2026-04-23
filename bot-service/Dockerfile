FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY app ./app
COPY db ./db
COPY pyproject.toml .

RUN pip install --no-cache-dir .

CMD ["sh", "-c", "python -m app.db.init_schema && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
