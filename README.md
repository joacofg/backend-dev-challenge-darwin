# Darwin AI Backend Challenge

This repository implements the Darwin AI backend take-home challenge as a small monorepo with:

- `connector-service`: Node.js LTS + Fastify webhook adapter for Telegram
- `bot-service`: Python 3.11+ + FastAPI expense processor backed by PostgreSQL
- `postgres`: database with the exact DDL provided in the challenge

## What The Solution Does
- Receives Telegram webhook messages in `connector-service`
- Normalizes the Telegram payload and forwards it to `bot-service`
- Validates the Telegram user against a PostgreSQL whitelist
- Uses LangChain with an OpenAI-backed model to detect and classify expenses
- Persists valid expenses in PostgreSQL
- Replies to Telegram with `[Category] expense added ✅` on success
- Ignores non-whitelisted users and non-expense messages

Additional design details live in [docs/architecture.md](/Users/joaquinfernandezdegamboa/Proj/backend-dev-challenge-darwin/docs/architecture.md) and [docs/api-contract.md](/Users/joaquinfernandezdegamboa/Proj/backend-dev-challenge-darwin/docs/api-contract.md).

## Stack
- `connector-service`: Node.js LTS, ESM, Fastify
- `bot-service`: Python 3.11+, FastAPI, SQLAlchemy async, LangChain
- `database`: PostgreSQL 16
- `local orchestration`: Docker Compose

## Local Setup
1. Copy `.env.example` to `.env` and fill in the secrets.
2. Start the stack:

```bash
docker compose up --build
```

3. Seed a whitelist user:

```bash
docker compose exec postgres psql -U postgres -d darwin_expenses -c "INSERT INTO users (telegram_id) VALUES ('123456789') ON CONFLICT DO NOTHING;"
```

4. Expose the connector publicly during local development with a tunnel such as `cloudflared`.
5. Register the Telegram webhook against:

```text
https://<public-url>/webhook/telegram
```

Telegram must send the header secret configured in `TELEGRAM_WEBHOOK_SECRET`.

## Required Environment Variables
At minimum, local end-to-end testing needs:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_WEBHOOK_SECRET`
- `BOT_SERVICE_SHARED_SECRET`
- `OPENAI_API_KEY`

The remaining variables already have sensible development defaults in `.env.example`.

## Services
- [connector-service/README.md](/Users/joaquinfernandezdegamboa/Proj/backend-dev-challenge-darwin/connector-service/README.md)
- [bot-service/README.md](/Users/joaquinfernandezdegamboa/Proj/backend-dev-challenge-darwin/bot-service/README.md)

## Testing
- `bot-service`

```bash
source .venv/bin/activate
cd bot-service
pytest
```

- `connector-service`

```bash
cd connector-service
npm test
```

## Notes On Production Behavior
- When `LLM_PROVIDER=openai` and a valid `OPENAI_API_KEY` is configured, the bot service uses LangChain/OpenAI as the runtime classification path.
- The heuristic extractor remains in the codebase for local development and test support when no LLM is configured.
- Once OpenAI is configured, the service no longer falls back silently to heuristics.

## Deployment Note
The original challenge encourages deployment, but does not make it mandatory. The exact wording is that deployment to Vercel, Railway, or a similar PaaS is encouraged for easier testing, while not mandatory.
