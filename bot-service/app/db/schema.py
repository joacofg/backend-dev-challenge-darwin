from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncEngine

SCHEMA_SQL_PATH = Path(__file__).resolve().parents[2] / "db" / "init" / "001_schema.sql"
EXPECTED_TABLES = ("users", "expenses")


def _read_statements() -> list[str]:
    schema_sql = SCHEMA_SQL_PATH.read_text(encoding="utf-8")
    return [statement.strip() for statement in schema_sql.split(";") if statement.strip()]


def should_bootstrap_schema(database_url: str) -> bool:
    return database_url.startswith(("postgresql", "postgres://"))


async def _table_exists(connection, table_name: str) -> bool:
    result = await connection.exec_driver_sql(f"SELECT to_regclass('public.{table_name}') IS NOT NULL")
    return bool(result.scalar())


async def ensure_schema(engine: AsyncEngine) -> None:
    async with engine.begin() as connection:
        existing_tables = {
            table_name: await _table_exists(connection, table_name) for table_name in EXPECTED_TABLES
        }
        if all(existing_tables.values()):
            return

        if any(existing_tables.values()):
            raise RuntimeError(
                "Database schema is partially initialized. Expected either all challenge tables or none."
            )

        for statement in _read_statements():
            await connection.exec_driver_sql(statement)
