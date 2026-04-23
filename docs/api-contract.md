# Internal API Contract

## Endpoint
`POST /v1/messages/process`

## Request
```json
{
  "telegram_user_id": "123456789",
  "message_text": "Pizza 20 bucks",
  "message_timestamp": "2026-04-22T18:30:00Z"
}
```

Headers:
- `Content-Type: application/json`
- `X-Service-Secret: <BOT_SERVICE_SHARED_SECRET>`

## Success Responses
Ignored outcome:

```json
{
  "action": "ignored"
}
```

Reply outcome:

```json
{
  "action": "reply",
  "reply_text": "[Food] expense added ✅"
}
```

## Error Responses
- `422`: malformed payload
- `401`: missing or invalid shared secret
- `500`: unexpected processing failure

## Semantics
- `ignored` means the connector must not send any Telegram response.
- `reply` means the connector must call Telegram `sendMessage`.
- Domain outcomes are returned with `200` to avoid conflating application flow with transport failure.
