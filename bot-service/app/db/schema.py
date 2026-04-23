from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncEngine

SCHEMA_SQL_PATH = Path(__file__).resolve().parents[2] / "db" / "init" / "001_schema.sql"


def _read_statements() -> list[str]:
    schema_sql = SCHEMA_SQL_PATH.read_text(encoding="utf-8")
    return [statement.strip() for statement in schema_sql.split(";") if statement.strip()]


def should_bootstrap_schema(database_url: str) -> bool:
    return database_url.startswith("postgresql")


async def ensure_schema(engine: AsyncEngine) -> None:
    async with engine.begin() as connection:
        for statement in _read_statements():
            await connection.exec_driver_sql(statement)
