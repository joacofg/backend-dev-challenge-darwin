# Connector Service

Node.js LTS + Fastify service that receives Telegram webhook updates, forwards normalized messages to the bot service, and sends Telegram replies when requested.

## Responsibilities
- Accept Telegram webhook requests
- Validate the webhook secret
- Normalize incoming Telegram messages
- Call the bot service internal HTTP API
- Reply to Telegram only when the bot service returns `action=reply`

## Environment Variables
- `PORT`
- `NODE_ENV`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_WEBHOOK_SECRET`
- `TELEGRAM_WEBHOOK_URL`
- `BOT_SERVICE_BASE_URL`
- `BOT_SERVICE_SHARED_SECRET`
- `REQUEST_TIMEOUT_MS`
- `LOG_LEVEL`

## Run Locally
```bash
npm install
npm start
```

## Docker
This service is usually run through the root `docker compose up --build` flow.

## Telegram Webhook
Telegram should POST to:

```text
/webhook/telegram
```

The connector expects the Telegram secret header:

```text
X-Telegram-Bot-Api-Secret-Token
```

If the secret does not match `TELEGRAM_WEBHOOK_SECRET`, the request is rejected.

## Test
```bash
npm test
```

## Notes
- The connector stays intentionally thin and stateless.
- Telegram-specific details are contained here and not leaked into the Python service.
- Domain decisions stay in `bot-service`; this service only routes and translates.
