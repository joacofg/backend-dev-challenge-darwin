import re
from decimal import Decimal, InvalidOperation

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from app.config.settings import Settings
from app.schemas.categories import ALLOWED_CATEGORIES
from app.schemas.http import ExpenseExtraction


class LLMExtractionSchema(BaseModel):
    is_expense: bool = Field(description="Whether the input describes a personal expense that should be stored.")
    description: str | None = Field(default=None, description="Short normalized description.")
    amount: str | None = Field(default=None, description="Positive decimal amount using dot separator.")
    category: str | None = Field(default=None, description="One allowed category label.")
    reasoning: str | None = Field(default=None, description="Short explanation.")


class ExpenseExtractor:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def extract(self, message_text: str) -> ExpenseExtraction:
        if self._can_use_langchain():
            return await self._extract_with_langchain(message_text)
        return self._extract_with_heuristic(message_text)

    def _can_use_langchain(self) -> bool:
        return self._settings.llm_provider == "openai" and bool(self._settings.openai_api_key)

    async def _extract_with_langchain(self, message_text: str) -> ExpenseExtraction:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=self._settings.llm_model,
            temperature=self._settings.llm_temperature,
            api_key=self._settings.openai_api_key,
        )
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You classify short Telegram messages. "
                    "Return structured data only. "
                    f"Allowed categories: {', '.join(ALLOWED_CATEGORIES)}. "
                    "If the message is not an expense, set is_expense=false and leave the remaining fields null.",
                ),
                ("human", "{message_text}"),
            ]
        )
        chain = prompt | llm.with_structured_output(LLMExtractionSchema)
        result = await chain.ainvoke({"message_text": message_text})
        return ExpenseExtraction.model_validate(result.model_dump())

    def _extract_with_heuristic(self, message_text: str) -> ExpenseExtraction:
        lowered = message_text.lower().strip()
        amount_match = re.search(r"(\d+(?:[.,]\d{1,2})?)", lowered)
        if not amount_match:
            return ExpenseExtraction(is_expense=False, reasoning="No amount detected.")

        amount = amount_match.group(1).replace(",", ".")
        try:
            parsed_amount = Decimal(amount)
        except InvalidOperation:
            return ExpenseExtraction(is_expense=False, reasoning="Amount is invalid.")

        if parsed_amount <= 0:
            return ExpenseExtraction(is_expense=False, reasoning="Amount must be positive.")

        description = self._clean_description(message_text)
        if not description:
            return ExpenseExtraction(is_expense=False, reasoning="Description missing.")

        return ExpenseExtraction(
            is_expense=True,
            description=description,
            amount=str(parsed_amount),
            category=self._infer_category(lowered),
            reasoning="Heuristic fallback extraction.",
        )

    def _clean_description(self, message_text: str) -> str:
        description = re.sub(r"\b\d+(?:[.,]\d{1,2})?\b", "", message_text, flags=re.IGNORECASE)
        description = re.sub(
            r"\b(?:bucks?|usd|dollars?|ars|pesos?|eur|euros?)\b",
            "",
            description,
            flags=re.IGNORECASE,
        )
        description = re.sub(r"\s+", " ", description)
        return description.strip(" -:")

    def _infer_category(self, lowered_text: str) -> str:
        category_keywords = {
            "Housing": ("rent", "mortgage", "apartment", "house"),
            "Transportation": ("uber", "cab", "taxi", "bus", "subway", "train", "fuel", "gas"),
            "Food": ("pizza", "burger", "food", "dinner", "lunch", "breakfast", "coffee", "groceries"),
            "Utilities": ("electricity", "water", "internet", "wifi", "phone", "utility"),
            "Insurance": ("insurance", "coverage"),
            "Medical/Healthcare": ("doctor", "pharmacy", "medicine", "hospital", "clinic"),
            "Savings": ("savings", "investment"),
            "Debt": ("loan", "credit card", "debt"),
            "Education": ("course", "book", "tuition", "school", "university"),
            "Entertainment": ("movie", "cinema", "netflix", "concert", "game"),
        }
        for category, keywords in category_keywords.items():
            if any(keyword in lowered_text for keyword in keywords):
                return category
        return "Other"
