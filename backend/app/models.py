from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )
    title: Mapped[str] = mapped_column(
        String,
        nullable=False
    )
    amount: Mapped[float] = mapped_column(
        Float, 
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )
    category: Mapped[str] = mapped_column(
        String, 
        nullable=False
    )
    transaction_date: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.today,
        nullable=False
    )