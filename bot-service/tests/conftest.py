from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db_session, get_expense_processor
from app.db.base import Base
from app.main import app
from app.models.user import User
from app.schemas.http import ExpenseExtraction
from app.services.expense_processor import ExpenseProcessor


class StubExtractor:
    def __init__(self, result: ExpenseExtraction) -> None:
        self.result = result

    async def extract(self, message_text: str) -> ExpenseExtraction:
        return self.result


@pytest.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    await db_session.execute(User.__table__.insert().values(id=1, telegram_id="123456789"))
    await db_session.commit()

    stub = StubExtractor(
        ExpenseExtraction(
            is_expense=True,
            description="Pizza",
            amount="20.00",
            category="Food",
            reasoning="stub",
        )
    )

    def _get_processor() -> ExpenseProcessor:
        return ExpenseProcessor(db_session, stub)

    async def _get_db_session() -> AsyncIterator[AsyncSession]:
        yield db_session

    app.dependency_overrides[get_expense_processor] = _get_processor
    app.dependency_overrides[get_db_session] = _get_db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"X-Service-Secret": "replace-me"}
