from app.db.schema import should_bootstrap_schema


def test_should_bootstrap_schema_accepts_postgres_alias() -> None:
    assert should_bootstrap_schema("postgres://user:secret@db:5432/railway") is True


def test_should_bootstrap_schema_rejects_non_postgres_urls() -> None:
    assert should_bootstrap_schema("sqlite+aiosqlite:///:memory:") is False
