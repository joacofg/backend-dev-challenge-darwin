export class TelegramClient {
  constructor({ botToken, fetchImpl = fetch }) {
    this.botToken = botToken;
    this.fetchImpl = fetchImpl;
  }

  async setWebhook({ url, secretToken }) {
    const response = await this.fetchImpl(`https://api.telegram.org/bot${this.botToken}/setWebhook`, {
      method: "POST",
      headers: {
        "content-type": "application/json"
      },
      body: JSON.stringify({
        url,
        secret_token: secretToken
      })
    });

    if (!response.ok) {
      throw new Error(`Telegram setWebhook failed with status ${response.status}`);
    }

    const payload = await response.json();
    if (!payload.ok) {
      throw new Error(`Telegram setWebhook rejected the request: ${payload.description ?? "unknown error"}`);
    }

    return payload;
  }

  async sendMessage({ chatId, text }) {
    const response = await this.fetchImpl(
      `https://api.telegram.org/bot${this.botToken}/sendMessage`,
      {
        method: "POST",
        headers: {
          "content-type": "application/json"
        },
        body: JSON.stringify({
          chat_id: chatId,
          text
        })
      }
    );

    if (!response.ok) {
      throw new Error(`Telegram sendMessage failed with status ${response.status}`);
    }
  }
}
