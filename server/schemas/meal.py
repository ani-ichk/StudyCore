from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MealBalanceResponse(BaseModel):
    student_id: int
    balance: float


class MealTopupRequest(BaseModel):
    student_id: int
    amount: float
    description: Optional[str] = None


class MealWithdrawRequest(BaseModel):
    student_id: int
    amount: float
    description: Optional[str] = None


class MealTransactionResponse(BaseModel):
    id: int
    amount: float
    transaction_type: str
    timestamp: datetime
    description: Optional[str] = None

    class Config:
        from_attributes = True