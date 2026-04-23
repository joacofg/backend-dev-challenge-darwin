from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProcessMessageRequest(BaseModel):
    telegram_user_id: str = Field(min_length=1)
    message_text: str = Field(min_length=1, max_length=4096)
    message_timestamp: datetime


class IgnoredResponse(BaseModel):
    action: Literal["ignored"]


class ReplyResponse(BaseModel):
    action: Literal["reply"]
    reply_text: str


class ExpenseExtraction(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    is_expense: bool
    description: str | None = None
    amount: str | None = None
    category: str | None = None
    reasoning: str | None = None
