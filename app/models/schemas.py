from pydantic import BaseModel
from typing import Optional
from datetime import datetime


def parse_dt(v: str | datetime) -> datetime:
    if isinstance(v, datetime):
        return v
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(v, fmt)
        except ValueError:
            continue
    raise ValueError(f"Invalid datetime format: {v!r}. Expected 'YYYY-MM-DD HH:MM:SS'")


class Expense(BaseModel):
    date: str
    amount: float

    @property
    def parsed_date(self) -> datetime:
        return parse_dt(self.date)


class Transaction(BaseModel):
    date: str
    amount: float
    ceiling: Optional[float] = None
    remanent: Optional[float] = None

    @property
    def parsed_date(self) -> datetime:
        return parse_dt(self.date)


class InvalidTransaction(Transaction):
    message: str


class QPeriod(BaseModel):
    fixed: float
    start: str
    end: str

    @property
    def start_dt(self) -> datetime:
        return parse_dt(self.start)

    @property
    def end_dt(self) -> datetime:
        return parse_dt(self.end)


class PPeriod(BaseModel):
    extra: float
    start: str
    end: str

    @property
    def start_dt(self) -> datetime:
        return parse_dt(self.start)

    @property
    def end_dt(self) -> datetime:
        return parse_dt(self.end)


class KPeriod(BaseModel):
    start: str
    end: str

    @property
    def start_dt(self) -> datetime:
        return parse_dt(self.start)

    @property
    def end_dt(self) -> datetime:
        return parse_dt(self.end)


ParseRequest = list[Expense]
ParseResponse = list[Transaction]


class ValidatorRequest(BaseModel):
    wage: float
    transactions: list[Transaction]


class ValidatorResponse(BaseModel):
    valid: list[Transaction]
    invalid: list[InvalidTransaction]


class FilterRequest(BaseModel):
    q: list[QPeriod] = []
    p: list[PPeriod] = []
    k: list[KPeriod] = []
    wage: float
    transactions: list[Expense]


class FilteredTransaction(Transaction):
    inKPeriod: bool


class FilterResponse(BaseModel):
    valid: list[FilteredTransaction]
    invalid: list[InvalidTransaction]


class ReturnsRequest(BaseModel):
    age: int
    wage: float
    inflation: float
    q: list[QPeriod] = []
    p: list[PPeriod] = []
    k: list[KPeriod] = []
    transactions: list[Expense]


class KPeriodResult(BaseModel):
    start: str
    end: str
    amount: float
    profit: float
    taxBenefit: float


class ReturnsResponse(BaseModel):
    totalTransactionAmount: float
    totalCeiling: float
    savingsByDates: list[KPeriodResult]


class PerformanceResponse(BaseModel):
    time: str
    memory: str
    threads: int
