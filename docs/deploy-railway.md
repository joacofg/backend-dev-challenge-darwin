# Deploying On Railway

This repository is ready to deploy to Railway as a small 3-service project:

- `connector-service`: public Node/Fastify webhook service
- `bot-service`: private Python/FastAPI service
- `postgres`: Railway-managed PostgreSQL

The recommended path is GitHub autodeploy. It is the easiest setup for an evaluator to reproduce from the repository.

## Why This Repo Is Railway-Ready
- `connector-service` already listens on `PORT`
- `bot-service` now listens on `PORT`
- `bot-service` boots the exact challenge schema from `bot-service/db/init/001_schema.sql`
- the bot healthcheck verifies database connectivity with `SELECT 1`
- the connector includes a script to register the Telegram webhook without code changes

## 1. Create The Railway Project
1. Create a new Railway project.
2. Add a PostgreSQL service from the Railway UI.
3. Add two services from the GitHub repository:
   - one for `connector-service`
   - one for `bot-service`

Use these exact service names to keep the internal URL predictable:

- `connector-service`
- `bot-service`

## 2. Configure Root Directories
For each code service, set the Railway root directory:

- `connector-service` -> `/connector-service`
- `bot-service` -> `/bot-service`

## 3. Configure Healthchecks
Set the healthcheck path on both services to:

```text
/health
```

## 4. Configure Environment Variables
Add the following variables in Railway.

### Shared between `connector-service` and `bot-service`
```text
BOT_SERVICE_SHARED_SECRET=<strong-random-secret>
```

### `bot-service`
```text
ENV=production
DATABASE_URL=${{Postgres.DATABASE_URL}}
LLM_PROVIDER=openai
LLM_MODEL=gpt-4.1-mini
LLM_TEMPERATURE=0
OPENAI_API_KEY=<your-openai-api-key>
LOG_LEVEL=info
```

### `connector-service`
```text
NODE_ENV=production
TELEGRAM_BOT_TOKEN=<your-telegram-bot-token>
TELEGRAM_WEBHOOK_SECRET=<strong-random-secret>
TELEGRAM_WEBHOOK_URL=https://<connector-public-domain>/webhook/telegram
BOT_SERVICE_BASE_URL=http://${{bot-service.RAILWAY_PRIVATE_DOMAIN}}:${{bot-service.PORT}}
BOT_SERVICE_SHARED_SECRET=<same-shared-secret-as-bot-service>
REQUEST_TIMEOUT_MS=5000
LOG_LEVEL=info
```

Notes:

- `BOT_SERVICE_BASE_URL` should use Railway reference variables instead of a hardcoded port, because Railway injects the runtime port for each service.
- Railway injects `PORT`, so you do not need to define it manually.
- The bot container runs `python -m app.db.init_schema` before starting Uvicorn, so no separate migration step is required for this challenge.

## 5. Deploy Order
Deploy in this order:

1. `Postgres`
2. `bot-service`
3. `connector-service`

This makes it easier to validate dependencies progressively.

## 6. Generate The Public Domain
In Railway, open `connector-service` and generate a public domain.

Then update:

```text
TELEGRAM_WEBHOOK_URL=https://<that-domain>/webhook/telegram
```

Redeploy `connector-service` after changing the variable.

## 7. Register The Telegram Webhook
After the connector public domain exists, register the webhook against Telegram.

From your local checkout:

```bash
cd connector-service
TELEGRAM_BOT_TOKEN=... \
TELEGRAM_WEBHOOK_SECRET=... \
TELEGRAM_WEBHOOK_URL=https://<connector-public-domain>/webhook/telegram \
npm run telegram:set-webhook
```

This uses the same secret that the connector validates on incoming webhook requests.

## 8. Seed A Whitelisted User
The app ignores Telegram users not present in `users`.

Insert your Telegram user id in Railway Postgres before testing the bot:

```sql
INSERT INTO users (telegram_id)
VALUES ('123456789')
ON CONFLICT DO NOTHING;
```

You can do this from the Railway Postgres SQL interface or any Postgres client connected to the Railway database.

## 9. Smoke Test
Minimum validation after deploy:

1. `GET https://<connector-public-domain>/health` returns `200`
2. `bot-service` healthcheck is green in Railway
3. webhook registration succeeds
4. a whitelisted Telegram user sends `Lunch 12.50`
5. Telegram receives `[Food] expense added ✅`
6. the row appears in `expenses`

## Notes
- The bot service stays Telegram-agnostic; only the connector is public.
- The database schema remains aligned with the original challenge DDL.
- The Railway setup is intentionally simple and reviewable, matching the scope of the take-home.
