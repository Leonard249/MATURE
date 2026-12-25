import os
from enum import Enum
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, create_engine, Session

# ENUMS 
class TransactionType(str, Enum):
    EXPENSE = "EXPENSE"
    INCOME = "INCOME"

class Category(str, Enum):
    SALARY = "Salary & Wages"
    GROCERIES = "Groceries"
    DINING = "Dining & Food" 
    TRANSPORT = "Transportation"
    UTILITIES = "Utilities & Bills"
    ENTERTAINMENT = "Entertainment"
    SHOPPING = "Shopping"
    HEALTH = "Health & Fitness"
    INVESTMENT = "Investment"
    OTHER_EXPENSE = "Other Expense"
    OTHER_INCOME = "Other Income"

# UNIFIED SCHEMAS 
class TransactionBase(SQLModel):
    transaction_type: TransactionType = Field(description="Incoming or outgoing money")
    date: str = Field(description="ISO date string in YYYY-MM-DD format")
    description: str = Field(description="Short summary of the transaction or vendor")
    category: Category = Field(description="Primary financial category classification")
    amount: float = Field(description="Positive numerical value")

class Transaction(TransactionBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ExtractionPayload(SQLModel):
    transactions: List[TransactionBase]

# for textual extraction in 
class TextRequest(BaseModel):
    text: str

# DATABASE ENGINE 
BASE_DIR = Path(__file__).resolve().parent.parent  # backend/ locally, /app in Docker
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

sqlite_file_path = DATA_DIR / "database.db"
sqlite_url = f"sqlite:///{sqlite_file_path}"
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session