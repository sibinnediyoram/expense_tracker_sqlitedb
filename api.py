from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from typing import Optional

from app.database import (
    init_db,
    insert_expense,
    fetch_all_expenses,
    fetch_monthly_total,
    update_expense,
    delete_expense,
)
from app.expense import Expense
from app.health import check_db_health
from app.metrics import get_metrics
from app.constants import CATEGORIES


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Expense Tracker API", version="1.0.0", lifespan=lifespan)


# ── Pydantic models ──────────────────────────────────────────────────────────

class ExpenseCreate(BaseModel):
    expense_date: str   # YYYY-MM-DD
    category: str
    amount: float
    description: Optional[str] = ""

    @field_validator("category")
    @classmethod
    def validate_category(cls, v):
        if v not in CATEGORIES:
            raise ValueError(f"category must be one of: {', '.join(CATEGORIES)}")
        return v

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError("amount must be a positive number")
        return v


class ExpenseResponse(BaseModel):
    id: int
    expense_date: str
    category: str
    amount: float
    description: str


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.post("/expenses", response_model=ExpenseResponse, status_code=201)
def create_expense(payload: ExpenseCreate):
    expense = Expense(
        expense_date=payload.expense_date,
        category=payload.category,
        amount=payload.amount,
        description=payload.description or "",
    )
    expense_id = insert_expense(expense)
    return ExpenseResponse(id=expense_id, **payload.model_dump())


@app.get("/expenses", response_model=list[ExpenseResponse])
def list_expenses():
    expenses = fetch_all_expenses()
    return [
        ExpenseResponse(
            id=e.id,
            expense_date=e.expense_date,
            category=e.category,
            amount=e.amount,
            description=e.description or "",
        )
        for e in expenses
    ]


@app.get("/expenses/monthly")
def monthly_total(year: int, month: int):
    if not (1 <= month <= 12):
        raise HTTPException(status_code=422, detail="month must be between 1 and 12")
    period = f"{year}-{month:02d}"
    total = fetch_monthly_total(period)
    return {"year": year, "month": month, "total": total}


@app.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def update(expense_id: int, payload: ExpenseCreate):
    expense = Expense(
        expense_date=payload.expense_date,
        category=payload.category,
        amount=payload.amount,
        description=payload.description or "",
    )
    rows_affected = update_expense(expense_id, expense)
    if rows_affected == 0:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return ExpenseResponse(id=expense_id, **payload.model_dump())


@app.delete("/expenses/{expense_id}", status_code=204)
def delete(expense_id: int):
    delete_expense(expense_id)


@app.get("/health")
def health():
    return check_db_health()


@app.get("/metrics")
def metrics():
    return get_metrics()
