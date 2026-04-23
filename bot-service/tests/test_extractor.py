from app.config.settings import Settings
from app.llm.extractor import ExpenseExtractor


async def test_heuristic_extractor_cleans_common_currency_words() -> None:
    extractor = ExpenseExtractor(
        Settings(
            LLM_PROVIDER="disabled",
            BOT_SERVICE_SHARED_SECRET="replace-me",
        )
    )

    result = await extractor.extract("Pizza 20 bucks")

    assert result.is_expense is True
    assert result.description == "Pizza"
    assert result.amount == "20"
    assert result.category == "Food"
