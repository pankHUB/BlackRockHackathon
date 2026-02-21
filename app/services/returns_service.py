from app.models.schemas import (
    Expense, QPeriod, PPeriod, KPeriod, KPeriodResult, ReturnsResponse,
)
from app.core.finance import (
    sum_remanents_for_k,
    calculate_nps_return,
    calculate_index_return,
)
from app.services.transaction_service import build_dated_remanents


def calculate_returns(
    expenses: list[Expense],
    q_periods: list[QPeriod],
    p_periods: list[PPeriod],
    k_periods: list[KPeriod],
    age: int,
    wage: float,
    inflation: float,
    mode: str,  # "nps" | "index"
) -> ReturnsResponse:
    dated_remanents, _, total_amount, total_ceiling = build_dated_remanents(
        expenses, q_periods, p_periods
    )

    savings_by_dates: list[KPeriodResult] = []

    for k in k_periods:
        amount = sum_remanents_for_k(k, dated_remanents)

        if mode == "nps":
            profit, tax_benefit = calculate_nps_return(amount, age, wage, inflation)
        else:
            profit, tax_benefit = calculate_index_return(amount, age, inflation)

        savings_by_dates.append(KPeriodResult(
            start=k.start,
            end=k.end,
            amount=round(amount, 2),
            profit=profit,
            taxBenefit=tax_benefit,
        ))

    return ReturnsResponse(
        totalTransactionAmount=round(total_amount, 2),
        totalCeiling=round(total_ceiling, 2),
        savingsByDates=savings_by_dates,
    )
