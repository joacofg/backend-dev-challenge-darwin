from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense import Expense


class ExpenseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        user_id: int,
        description: str,
        amount: Decimal,
        category: str,
        added_at: datetime | None = None,
    ) -> None:
        timestamp = (added_at or datetime.now(timezone.utc)).replace(tzinfo=None)
        self._session.add(
            Expense(
                user_id=user_id,
                description=description,
                amount=amount,
                category=category,
                added_at=timestamp,
            )
        )
