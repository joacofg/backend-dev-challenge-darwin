import { z } from "zod";

const settingsSchema = z.object({
  PORT: z.coerce.number().int().positive().default(3000),
  NODE_ENV: z.string().default("development"),
  TELEGRAM_BOT_TOKEN: z.string().min(1),
  TELEGRAM_WEBHOOK_SECRET: z.string().min(1),
  TELEGRAM_WEBHOOK_URL: z.string().url(),
  BOT_SERVICE_BASE_URL: z.string().url(),
  BOT_SERVICE_SHARED_SECRET: z.string().min(1),
  REQUEST_TIMEOUT_MS: z.coerce.number().int().positive().default(5000),
  LOG_LEVEL: z.string().default("info")
});

export function getSettings(env = process.env) {
  return settingsSchema.parse(env);
}
