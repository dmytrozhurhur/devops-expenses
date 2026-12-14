from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    amount: float = Field(gt=0, description="Сума витрати, більше 0")
    category: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)


class ExpenseOut(ExpenseCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime | None = None


class PredictRequest(BaseModel):
    description: str = Field(min_length=1, max_length=500)


class PredictResponse(BaseModel):
    category: str
    confidence: float
    model_accuracy: float
    model_trained_at: str


class CategorySummary(BaseModel):
    category: str
    total: float
