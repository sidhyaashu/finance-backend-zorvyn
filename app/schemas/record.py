from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
from typing import Optional
from enum import Enum
import uuid


class RecordType(str, Enum):
    income = "income"
    expense = "expense"


class RecordCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Must be a positive number")
    type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    date: date
    notes: Optional[str] = None


class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[date] = None
    notes: Optional[str] = None


class RecordResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    amount: float
    type: RecordType
    category: Optional[str]
    date: date
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}