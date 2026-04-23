export class BotServiceClient {
  constructor({ baseUrl, sharedSecret, timeoutMs, fetchImpl = fetch }) {
    this.baseUrl = baseUrl;
    this.sharedSecret = sharedSecret;
    this.timeoutMs = timeoutMs;
    this.fetchImpl = fetchImpl;
  }

  async processMessage(payload) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), this.timeoutMs);

    try {
      const response = await this.fetchImpl(`${this.baseUrl}/v1/messages/process`, {
        method: "POST",
        headers: {
          "content-type": "application/json",
          "x-service-secret": this.sharedSecret
        },
        body: JSON.stringify(payload),
        signal: controller.signal
      });

      if (!response.ok) {
        throw new Error(`Bot service request failed with status ${response.status}`);
      }

      return await response.json();
    } finally {
      clearTimeout(timeout);
    }
  }
}
