import { TelegramClient } from "../telegram/client.js";

function requireEnv(name) {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }

  return value;
}

const botToken = requireEnv("TELEGRAM_BOT_TOKEN");
const webhookSecret = requireEnv("TELEGRAM_WEBHOOK_SECRET");
const webhookUrl = requireEnv("TELEGRAM_WEBHOOK_URL");

const telegramClient = new TelegramClient({
  botToken
});

await telegramClient.setWebhook({
  url: webhookUrl,
  secretToken: webhookSecret
});

console.log(`Telegram webhook configured for ${webhookUrl}`);
