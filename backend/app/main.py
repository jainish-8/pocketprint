
from datetime import datetime
from typing import Literal

from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .database import engine, Base, get_db
from . import models, schemas

from fastapi.middleware.cors import CORSMiddleware


# Initialize FastAPI
app = FastAPI(title="Pocketprint API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)


# Commit database changes safely
def commit_changes(db: Session):
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database operation failed. Please try again."
        )


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Pocketprint!",
        "status": "running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Create a new transaction
@app.post(
    "/transactions/",
    response_model=schemas.TransactionResponse
)
def create_transaction(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(get_db)
):
    new_transaction = models.Transaction(
        title=transaction.title,
        amount=transaction.amount,
        type=transaction.type,
        category=transaction.category,
        transaction_date=transaction.transaction_date
    )

    db.add(new_transaction)
    commit_changes(db)
    db.refresh(new_transaction)

    return new_transaction


# Retrieve transactions with optional filters
@app.get(
    "/transactions/",
    response_model=list[schemas.TransactionResponse]
)
def get_transactions(
    transaction_type: Literal["income", "expense"] | None = Query(
        default=None,
        alias="type"
    ),
    category: str | None = Query(
        default=None,
        max_length=50
    ),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    search: str | None = Query(
        default=None,
        max_length=100
    ),
    db: Session = Depends(get_db)
):
    # Validate date range
    if start_date and end_date:
        if (
            (start_date.tzinfo is None) !=
            (end_date.tzinfo is None)
        ):
            raise HTTPException(
                status_code=422,
                detail="Both dates must use the same timezone format"
            )

        if start_date > end_date:
            raise HTTPException(
                status_code=422,
                detail="start_date cannot be later than end_date"
            )

    # Clean category filter
    if category is not None:
        category = category.strip()

        if not category:
            raise HTTPException(
                status_code=422,
                detail="Category filter cannot be empty"
            )

    # Clean search input
    if search is not None:
        search = search.strip()

        if not search:
            raise HTTPException(
                status_code=422,
                detail="Search query cannot be empty"
            )

    query = db.query(models.Transaction)

    # Filter by transaction type
    if transaction_type:
        query = query.filter(
            models.Transaction.type == transaction_type
        )

    # Filter by category
    if category:
        query = query.filter(
            models.Transaction.category == category
        )

    # Filter by start date
    if start_date:
        query = query.filter(
            models.Transaction.transaction_date >= start_date
        )

    # Filter by end date
    if end_date:
        query = query.filter(
            models.Transaction.transaction_date <= end_date
        )

    # Search transactions by title
    if search:
        query = query.filter(
            models.Transaction.title.ilike(f"%{search}%")
        )

    return query.all()


# Get monthly financial summary
@app.get("/summary/monthly")
def monthly_summary(
    year: int | None = Query(
        default=None,
        ge=2000,
        le=9999
    ),
    month: int | None = Query(
        default=None,
        ge=1,
        le=12
    ),
    db: Session = Depends(get_db)
):
    # Get current date dynamically
    current_date = datetime.now()

    # Use current year and month when not provided
    year = year if year is not None else current_date.year
    month = month if month is not None else current_date.month

    # Calculate the requested month's date range
    start_date = datetime(year, month, 1)

    if month == 12 and year == 9999:
        # No representable datetime exists for year 10000.
        # Therefore, only apply the lower date boundary.
        end_date = None
    elif month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)

    # Build common date filters
    income_query = db.query(
        func.coalesce(func.sum(models.Transaction.amount), 0)
    ).filter(
        models.Transaction.type == "income",
        models.Transaction.transaction_date >= start_date
    )

    expense_query = db.query(
        func.coalesce(func.sum(models.Transaction.amount), 0)
    ).filter(
        models.Transaction.type == "expense",
        models.Transaction.transaction_date >= start_date
    )

    if end_date is not None:
        income_query = income_query.filter(
            models.Transaction.transaction_date < end_date
        )

        expense_query = expense_query.filter(
            models.Transaction.transaction_date < end_date
        )

    total_income = income_query.scalar()
    total_expenses = expense_query.scalar()

    balance = total_income - total_expenses

    return {
        "year": year,
        "month": month,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }


# Retrieve a single transaction by ID
@app.get(
    "/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse
)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction


# Update an existing transaction
@app.put(
    "/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse
)
def update_transaction(
    transaction_id: int,
    updated_data: schemas.TransactionCreate,
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    transaction.title = updated_data.title
    transaction.amount = updated_data.amount
    transaction.type = updated_data.type
    transaction.category = updated_data.category
    transaction.transaction_date = updated_data.transaction_date

    commit_changes(db)
    db.refresh(transaction)

    return transaction


# Delete an existing transaction
@app.delete("/transactions/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    db.delete(transaction)
    commit_changes(db)

    return {
        "message": "Transaction deleted successfully",
        "id": transaction_id
    }
