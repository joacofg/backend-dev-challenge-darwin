import Fastify from "fastify";

import { telegramUpdateSchema } from "../types/telegram.js";

function buildProcessPayload(message) {
  return {
    telegram_user_id: String(message.from.id),
    message_text: message.text,
    message_timestamp: new Date(message.date * 1000).toISOString()
  };
}

export function createApp({ settings, botServiceClient, telegramClient }) {
  const app = Fastify({
    logger: {
      level: settings.LOG_LEVEL
    }
  });

  app.get("/health", async () => ({ status: "ok" }));

  app.post("/webhook/telegram", async (request, reply) => {
    const secret = request.headers["x-telegram-bot-api-secret-token"];
    if (secret !== settings.TELEGRAM_WEBHOOK_SECRET) {
      return reply.code(401).send({ error: "Invalid webhook secret." });
    }

    const parsed = telegramUpdateSchema.safeParse(request.body);
    if (!parsed.success) {
      return reply.code(400).send({ error: "Invalid Telegram payload." });
    }

    const { message } = parsed.data;
    if (!message?.text || !message.from) {
      return reply.code(200).send({ status: "ignored" });
    }

    const outcome = await botServiceClient.processMessage(buildProcessPayload(message));
    if (outcome.action === "reply") {
      await telegramClient.sendMessage({
        chatId: message.chat.id,
        text: outcome.reply_text
      });
    }

    return reply.code(200).send({ status: "ok" });
  });

  return app;
}
