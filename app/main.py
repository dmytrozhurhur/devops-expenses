from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Expense
from app.predict import predict_category
from app.schemas import (
    CategorySummary,
    ExpenseCreate,
    ExpenseOut,
    PredictRequest,
    PredictResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Трекер витрат", lifespan=lifespan)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.post("/predict", response_model=PredictResponse)
def predict(data: PredictRequest):
    try:
        return predict_category(data.description)
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="Модель ще не навчена")


@app.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(data: ExpenseCreate, db: Session = Depends(get_db)):
    expense = Expense(**data.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(db: Session = Depends(get_db)):
    return db.scalars(select(Expense).order_by(Expense.id)).all()


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Витрату не знайдено")
    db.delete(expense)
    db.commit()


@app.get("/expenses/summary", response_model=list[CategorySummary])
def expenses_summary(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Expense.category, func.sum(Expense.amount).label("total"))
        .group_by(Expense.category)
        .order_by(Expense.category)
    ).all()
    return [CategorySummary(category=c, total=round(t, 2)) for c, t in rows]
