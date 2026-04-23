import test from "node:test";
import assert from "node:assert/strict";

import { createApp } from "../src/server/create-app.js";

function buildSettings() {
  return {
    PORT: 3000,
    NODE_ENV: "test",
    TELEGRAM_BOT_TOKEN: "token",
    TELEGRAM_WEBHOOK_SECRET: "secret",
    TELEGRAM_WEBHOOK_URL: "https://example.com/webhook/telegram",
    BOT_SERVICE_BASE_URL: "http://bot-service:8000",
    BOT_SERVICE_SHARED_SECRET: "shared-secret",
    REQUEST_TIMEOUT_MS: 5000,
    LOG_LEVEL: "silent"
  };
}

test("replies to Telegram when bot service returns reply", async () => {
  const calls = {
    processPayload: null,
    sendMessage: null
  };

  const app = createApp({
    settings: buildSettings(),
    botServiceClient: {
      async processMessage(payload) {
        calls.processPayload = payload;
        return { action: "reply", reply_text: "[Food] expense added ✅" };
      }
    },
    telegramClient: {
      async sendMessage(payload) {
        calls.sendMessage = payload;
      }
    }
  });

  const response = await app.inject({
    method: "POST",
    url: "/webhook/telegram",
    headers: {
      "x-telegram-bot-api-secret-token": "secret"
    },
    payload: {
      update_id: 1,
      message: {
        message_id: 10,
        date: 1713800000,
        text: "Pizza 20 bucks",
        chat: { id: 987 },
        from: { id: 123456789 }
      }
    }
  });

  assert.equal(response.statusCode, 200);
  assert.deepEqual(JSON.parse(response.payload), { status: "ok" });
  assert.deepEqual(calls.processPayload, {
    telegram_user_id: "123456789",
    message_text: "Pizza 20 bucks",
    message_timestamp: "2024-04-22T15:33:20.000Z"
  });
  assert.deepEqual(calls.sendMessage, {
    chatId: 987,
    text: "[Food] expense added ✅"
  });

  await app.close();
});

test("stays silent when bot service returns ignored", async () => {
  let sentMessage = false;

  const app = createApp({
    settings: buildSettings(),
    botServiceClient: {
      async processMessage() {
        return { action: "ignored" };
      }
    },
    telegramClient: {
      async sendMessage() {
        sentMessage = true;
      }
    }
  });

  const response = await app.inject({
    method: "POST",
    url: "/webhook/telegram",
    headers: {
      "x-telegram-bot-api-secret-token": "secret"
    },
    payload: {
      update_id: 1,
      message: {
        message_id: 10,
        date: 1713800000,
        text: "hello there",
        chat: { id: 987 },
        from: { id: 123456789 }
      }
    }
  });

  assert.equal(response.statusCode, 200);
  assert.equal(sentMessage, false);

  await app.close();
});

test("rejects invalid webhook secret", async () => {
  const app = createApp({
    settings: buildSettings(),
    botServiceClient: {
      async processMessage() {
        throw new Error("should not be called");
      }
    },
    telegramClient: {
      async sendMessage() {
        throw new Error("should not be called");
      }
    }
  });

  const response = await app.inject({
    method: "POST",
    url: "/webhook/telegram",
    headers: {
      "x-telegram-bot-api-secret-token": "wrong"
    },
    payload: {
      update_id: 1
    }
  });

  assert.equal(response.statusCode, 401);

  await app.close();
});
