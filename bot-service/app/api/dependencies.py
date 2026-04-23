from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings, get_settings
from app.db.session import get_db_session
from app.llm.extractor import ExpenseExtractor
from app.services.expense_processor import ExpenseProcessor


def get_runtime_settings() -> Settings:
    return get_settings()


def verify_service_secret(
    x_service_secret: str = Header(default="", alias="X-Service-Secret"),
    settings: Settings = Depends(get_runtime_settings),
) -> None:
    if x_service_secret != settings.bot_service_shared_secret:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid shared secret.")


def get_expense_processor(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_runtime_settings),
) -> ExpenseProcessor:
    return ExpenseProcessor(session, ExpenseExtractor(settings))
