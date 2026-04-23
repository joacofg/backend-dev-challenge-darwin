from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def test_healthcheck_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_process_message_persists_expense(
    client: AsyncClient, db_session: AsyncSession, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/v1/messages/process",
        headers=auth_headers,
        json={
            "telegram_user_id": "123456789",
            "message_text": "Pizza 20 bucks",
            "message_timestamp": "2026-04-22T18:30:00Z",
        },
    )

    assert response.status_code == 200
    assert response.json() == {"action": "reply", "reply_text": "[Food] expense added ✅"}

    result = await db_session.execute(text('SELECT description, category FROM expenses'))
    row = result.one()
    assert row.description == "Pizza"
    assert row.category == "Food"


async def test_process_message_rejects_invalid_secret(client: AsyncClient) -> None:
    response = await client.post(
        "/v1/messages/process",
        headers={"X-Service-Secret": "wrong"},
        json={
            "telegram_user_id": "123456789",
            "message_text": "Pizza 20 bucks",
            "message_timestamp": "2026-04-22T18:30:00Z",
        },
    )

    assert response.status_code == 401
