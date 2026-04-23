import { BotServiceClient } from "./bot-client/client.js";
import { getSettings } from "./config/settings.js";
import { createApp } from "./server/create-app.js";
import { TelegramClient } from "./telegram/client.js";

const settings = getSettings();

const botServiceClient = new BotServiceClient({
  baseUrl: settings.BOT_SERVICE_BASE_URL,
  sharedSecret: settings.BOT_SERVICE_SHARED_SECRET,
  timeoutMs: settings.REQUEST_TIMEOUT_MS
});

const telegramClient = new TelegramClient({
  botToken: settings.TELEGRAM_BOT_TOKEN
});

const app = createApp({ settings, botServiceClient, telegramClient });

try {
  await app.listen({
    host: "0.0.0.0",
    port: settings.PORT
  });
} catch (error) {
  app.log.error(error);
  process.exit(1);
}
