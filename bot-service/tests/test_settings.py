from app.config.settings import Settings, normalize_database_url


def test_normalize_database_url_keeps_asyncpg_url() -> None:
    url = "postgresql+asyncpg://postgres:postgres@postgres:5432/darwin_expenses"

    assert normalize_database_url(url) == url


def test_normalize_database_url_converts_postgresql_url() -> None:
    url = "postgresql://user:secret@db.railway.internal:5432/railway"

    assert normalize_database_url(url) == "postgresql+asyncpg://user:secret@db.railway.internal:5432/railway"


def test_normalize_database_url_converts_postgres_alias() -> None:
    url = "postgres://user:secret@db.railway.internal:5432/railway?sslmode=require"

    assert (
        normalize_database_url(url)
        == "postgresql+asyncpg://user:secret@db.railway.internal:5432/railway?sslmode=require"
    )


def test_settings_expose_normalized_database_url() -> None:
    settings = Settings(DATABASE_URL="postgresql://user:secret@db.railway.internal:5432/railway")

    assert settings.normalized_database_url == "postgresql+asyncpg://user:secret@db.railway.internal:5432/railway"
