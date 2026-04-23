from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session, get_expense_processor, verify_service_secret
from app.schemas.http import IgnoredResponse, ProcessMessageRequest, ReplyResponse
from app.services.expense_processor import ExpenseProcessor

router = APIRouter()


@router.get("/health")
async def healthcheck(session: AsyncSession = Depends(get_db_session)) -> dict[str, str]:
    await session.execute(text("SELECT 1"))
    return {"status": "ok"}


@router.post(
    "/v1/messages/process",
    dependencies=[Depends(verify_service_secret)],
    response_model=IgnoredResponse | ReplyResponse,
)
async def process_message(
    payload: ProcessMessageRequest,
    processor: ExpenseProcessor = Depends(get_expense_processor),
) -> IgnoredResponse | ReplyResponse:
    return await processor.process(payload)
