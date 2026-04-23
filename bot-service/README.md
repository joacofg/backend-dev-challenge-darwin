# Bot Service

Python 3.11+ FastAPI service that owns whitelist validation, expense detection, extraction, validation, and persistence.

## Responsibilities
- Accept normalized requests from `connector-service`
- Check whether the Telegram user exists in the whitelist
- Classify whether the message describes an expense
- Extract `description`, `amount`, and `category`
- Validate all extracted data before DB writes
- Persist valid expenses and return a connector-friendly outcome

## Environment Variables
- `PORT`
- `ENV`
- `DATABASE_URL`
- `BOT_SERVICE_SHARED_SECRET`
- `LLM_PROVIDER`
- `LLM_MODEL`
- `LLM_TEMPERATURE`
- `OPENAI_API_KEY`
- `LOG_LEVEL`

## Run Locally
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
python -m app.db.init_schema
uvicorn app.main:app --reload --port 8000
```

If you are using the root `docker compose up --build` flow, you do not need to run the schema bootstrap manually.

## Runtime Behavior
- If `LLM_PROVIDER=openai` and `OPENAI_API_KEY` is valid, expense extraction runs through LangChain + OpenAI.
- If no LLM is configured, the service can still run with a small heuristic extractor for local development and test support.
- When OpenAI mode is enabled, failures are not silently masked by the heuristic path.
- In containerized deployments, the service initializes the exact challenge schema from `db/init/001_schema.sql` before starting Uvicorn.

## API
Main endpoint:

```text
POST /v1/messages/process
```

Healthcheck:

```text
GET /health
```

## Test
```bash
.venv/bin/python -m pytest
```

## Notes
- Categories are validated against the fixed list from the challenge before any DB write.
- The database schema intentionally stays aligned with the original challenge DDL.
- The `/health` endpoint also verifies database connectivity, which makes it suitable for Railway healthchecks.
