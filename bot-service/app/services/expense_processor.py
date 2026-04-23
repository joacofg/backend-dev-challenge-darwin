from decimal import Decimal, InvalidOperation

from sqlalchemy.ext.asyncio import AsyncSession

from app.llm.extractor import ExpenseExtractor
from app.repositories.expenses import ExpenseRepository
from app.repositories.users import UserRepository
from app.schemas.categories import ALLOWED_CATEGORIES
from app.schemas.http import ExpenseExtraction, IgnoredResponse, ProcessMessageRequest, ReplyResponse


class ExpenseProcessor:
    def __init__(self, session: AsyncSession, extractor: ExpenseExtractor) -> None:
        self._session = session
        self._extractor = extractor
        self._users = UserRepository(session)
        self._expenses = ExpenseRepository(session)

    async def process(self, request: ProcessMessageRequest) -> IgnoredResponse | ReplyResponse:
        user = await self._users.get_by_telegram_id(request.telegram_user_id)
        if user is None:
            return IgnoredResponse(action="ignored")

        extraction = await self._extractor.extract(request.message_text)
        validated = self._validate_extraction(extraction)
        if validated is None:
            return IgnoredResponse(action="ignored")

        description, amount, category = validated
        await self._expenses.create(
            user_id=user.id,
            description=description,
            amount=amount,
            category=category,
            added_at=request.message_timestamp,
        )
        await self._session.commit()
        return ReplyResponse(action="reply", reply_text=f"[{category}] expense added ✅")

    def _validate_extraction(self, extraction: ExpenseExtraction) -> tuple[str, Decimal, str] | None:
        if not extraction.is_expense:
            return None

        if not extraction.description:
            return None

        if not extraction.amount:
            return None

        try:
            amount = Decimal(extraction.amount)
        except InvalidOperation:
            return None

        if amount <= 0:
            return None

        category = extraction.category
        if category not in ALLOWED_CATEGORIES:
            return None

        return extraction.description.strip(), amount, category
