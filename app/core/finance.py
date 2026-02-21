import math
from datetime import datetime

from app.models.schemas import QPeriod, PPeriod, KPeriod, parse_dt

NPS_RATE = 0.0711
INDEX_RATE = 0.1449
NPS_MAX_DEDUCTION = 200_000.0
NPS_INCOME_PCT = 0.10
MIN_INVESTMENT_YEARS = 5
RETIREMENT_AGE = 60
ROUNDING_BASE = 100


def compute_ceiling(amount: float) -> float:
    if amount % ROUNDING_BASE == 0:
        return amount + ROUNDING_BASE
    return math.ceil(amount / ROUNDING_BASE) * ROUNDING_BASE


def compute_remanent(amount: float, ceiling: float) -> float:
    return ceiling - amount


def apply_q_rules(dt: datetime, remanent: float, q_periods: list[QPeriod]) -> float:
    matching = [
        (i, q) for i, q in enumerate(q_periods)
        if q.start_dt <= dt <= q.end_dt
    ]
    if not matching:
        return remanent

    # latest start wins; ties go to first in list
    matching.sort(key=lambda x: (-x[1].start_dt.timestamp(), x[0]))
    return matching[0][1].fixed


def apply_p_rules(dt: datetime, remanent: float, p_periods: list[PPeriod]) -> float:
    for p in p_periods:
        if p.start_dt <= dt <= p.end_dt:
            remanent += p.extra
    return remanent


def sum_remanents_for_k(k: KPeriod, dated_remanents: list[tuple[datetime, float]]) -> float:
    return sum(rem for dt, rem in dated_remanents if k.start_dt <= dt <= k.end_dt)


def investment_years(age: int) -> int:
    return max(RETIREMENT_AGE - age, MIN_INVESTMENT_YEARS)


def compound_interest(principal: float, rate: float, years: int) -> float:
    # A = P * (1 + r)^t
    return principal * ((1 + rate) ** years)


def inflation_adjust(amount: float, inflation_pct: float, years: int) -> float:
    # real value = nominal / (1 + inflation)^t
    rate = inflation_pct / 100
    return amount / ((1 + rate) ** years)


def compute_tax(income: float) -> float:
    tax = 0.0
    slabs = [
        (700_000, 0.0),
        (1_000_000, 0.10),
        (1_200_000, 0.15),
        (1_500_000, 0.20),
        (float("inf"), 0.30),
    ]
    prev_limit = 0.0
    for limit, rate in slabs:
        if income <= prev_limit:
            break
        taxable = min(income, limit) - prev_limit
        tax += taxable * rate
        prev_limit = limit
    return tax


def compute_nps_tax_benefit(invested: float, annual_income: float) -> float:
    # deduction = min(invested, 10% of income, 2L cap)
    deduction = min(invested, NPS_INCOME_PCT * annual_income, NPS_MAX_DEDUCTION)
    return compute_tax(annual_income) - compute_tax(annual_income - deduction)


def calculate_nps_return(
    amount: float,
    age: int,
    wage: float,
    inflation_pct: float,
) -> tuple[float, float]:
    years = investment_years(age)
    annual_income = wage * 12

    final_value = compound_interest(amount, NPS_RATE, years)
    real_value = inflation_adjust(final_value, inflation_pct, years)
    profit = round(real_value - amount, 2)
    tax_benefit = round(compute_nps_tax_benefit(amount, annual_income), 2)

    return profit, tax_benefit


def calculate_index_return(
    amount: float,
    age: int,
    inflation_pct: float,
) -> tuple[float, float]:
    years = investment_years(age)

    final_value = compound_interest(amount, INDEX_RATE, years)
    real_value = inflation_adjust(final_value, inflation_pct, years)
    profit = round(real_value - amount, 2)

    return profit, 0.0
