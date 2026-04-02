from pydantic import BaseModel
from datetime import date

class RecordCreate(BaseModel):
    amount: float
    category: str
    date: date