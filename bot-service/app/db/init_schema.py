import asyncio

from sqlalchemy.exc import SQLAlchemyError

from app.config.settings import get_settings
from app.db.schema import ensure_schema, should_bootstrap_schema
from app.db.session import engine

MAX_ATTEMPTS = 10
RETRY_DELAY_SECONDS = 2


async def main() -> None:
    settings = get_settings()
    if not should_bootstrap_schema(settings.database_url):
        return

    try:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                await ensure_schema(engine)
                return
            except (OSError, SQLAlchemyError):
                if attempt == MAX_ATTEMPTS:
                    raise
                await asyncio.sleep(RETRY_DELAY_SECONDS)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
