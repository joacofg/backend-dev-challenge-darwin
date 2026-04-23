# Architecture

## Components
- `connector-service`
  - Receives Telegram webhook updates.
  - Extracts the minimum normalized fields required by the bot service.
  - Calls the internal HTTP contract.
  - Sends Telegram replies only for successful expense additions.

- `bot-service`
  - Validates the connector request.
  - Checks if the Telegram user is whitelisted in PostgreSQL.
  - Uses LangChain to classify and extract candidate expense data.
  - Applies deterministic validation before any database write.
  - Persists valid expenses and returns a reply action.

- `postgres`
  - Stores whitelist users and expenses using the exact challenge schema.

## Design Notes
- Telegram-specific concerns stay in Node.js.
- Business logic and persistence stay in Python.
- The connector stays thin and stateless.
- The bot service is async end-to-end to satisfy concurrency requirements.
- The LLM is treated as an untrusted parser whose output is always validated in code.

## Small Differentiator
Both services expose lightweight health endpoints and include request IDs in logs when available to improve operability without adding heavy infrastructure.
