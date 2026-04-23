from datetime import datetime, timezone

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.http import ExpenseExtraction, ProcessMessageRequest
from app.services.expense_processor import ExpenseProcessor


class StubExtractor:
    def __init__(self, result: ExpenseExtraction) -> None:
        self._result = result

    async def extract(self, message_text: str) -> ExpenseExtraction:
        return self._result


@pytest.mark.parametrize(
    ("telegram_user_id", "extraction", "expected_action"),
    [
        (
            "missing",
            ExpenseExtraction(is_expense=True, description="Pizza", amount="12", category="Food"),
            "ignored",
        ),
        (
            "123456789",
            ExpenseExtraction(is_expense=False, reasoning="Not an expense"),
            "ignored",
        ),
        (
            "123456789",
            ExpenseExtraction(is_expense=True, description="Pizza", amount="-1", category="Food"),
            "ignored",
        ),
        (
            "123456789",
            ExpenseExtraction(is_expense=True, description="Pizza", amount="12", category="Invalid"),
            "ignored",
        ),
    ],
)
async def test_process_ignored_paths(
    db_session: AsyncSession, telegram_user_id: str, extraction: ExpenseExtraction, expected_action: str
) -> None:
    await db_session.execute(text('INSERT INTO users ("telegram_id") VALUES (\'123456789\')'))
    await db_session.commit()

    processor = ExpenseProcessor(db_session, StubExtractor(extraction))
    response = await processor.process(
        ProcessMessageRequest(
            telegram_user_id=telegram_user_id,
            message_text="ignored",
            message_timestamp=datetime.now(timezone.utc),
        )
    )

    assert response.action == expected_action
    result = await db_session.execute(text("SELECT COUNT(*) FROM expenses"))
    assert result.scalar_one() == 0


async def test_process_accepts_valid_expense(db_session: AsyncSession) -> None:
    await db_session.execute(text('INSERT INTO users ("telegram_id") VALUES (\'123456789\')'))
    await db_session.commit()

    processor = ExpenseProcessor(
        db_session,
        StubExtractor(
            ExpenseExtraction(is_expense=True, description="Lunch", amount="15.50", category="Food")
        ),
    )

    response = await processor.process(
        ProcessMessageRequest(
            telegram_user_id="123456789",
            message_text="Lunch 15.50",
            message_timestamp=datetime.now(timezone.utc),
        )
    )

    assert response.action == "reply"
    result = await db_session.execute(text("SELECT COUNT(*) FROM expenses"))
    assert result.scalar_one() == 1
