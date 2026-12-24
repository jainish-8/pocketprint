
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(
        min_length=1,
        max_length=100
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    type: Literal["income", "expense"] = Field(
        ...,
        description="Type of transaction: income or expense"
    )

    category: str = Field(
        min_length=1,
        max_length=50
    )

    transaction_date: datetime = Field(
        default_factory=datetime.today,
        description="Date and time of the transaction"
    )


class TransactionResponse(BaseModel):
    id: int
    title: str
    amount: Decimal
    type: Literal["income", "expense"]
    category: str
    transaction_date: datetime

    model_config = ConfigDict(from_attributes=True)
