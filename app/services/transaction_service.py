from datetime import datetime
from app.models.schemas import (
    Expense, Transaction, InvalidTransaction,
    FilteredTransaction, QPeriod, PPeriod, KPeriod, parse_dt,
)
from app.core.finance import compute_ceiling, compute_remanent, apply_q_rules, apply_p_rules


def parse_transactions(expenses: list[Expense]) -> list[Transaction]:
    result = []
    for exp in expenses:
        ceiling = compute_ceiling(exp.amount)
        remanent = compute_remanent(exp.amount, ceiling)
        result.append(Transaction(
            date=exp.date,
            amount=exp.amount,
            ceiling=ceiling,
            remanent=remanent,
        ))
    return result


def _validate_transaction(t: Transaction) -> str | None:
    if t.amount < 0:
        return "Negative amounts are not allowed"
    if t.ceiling is not None and t.ceiling < 0:
        return "Negative ceiling is not allowed"
    if t.remanent is not None and t.remanent < 0:
        return "Negative remanent is not allowed"
    return None


def validate_transactions(
    transactions: list[Transaction],
    wage: float,
) -> tuple[list[Transaction], list[InvalidTransaction]]:
    valid: list[Transaction] = []
    invalid: list[InvalidTransaction] = []
    seen_dates: set[str] = set()

    for t in transactions:
        if t.date in seen_dates:
            invalid.append(InvalidTransaction(**t.model_dump(), message="Duplicate transaction"))
            continue
        seen_dates.add(t.date)

        error = _validate_transaction(t)
        if error:
            invalid.append(InvalidTransaction(**t.model_dump(), message=error))
        else:
            valid.append(t)

    return valid, invalid


def filter_transactions(
    expenses: list[Expense],
    q_periods: list[QPeriod],
    p_periods: list[PPeriod],
    k_periods: list[KPeriod],
    wage: float,
) -> tuple[list[FilteredTransaction], list[InvalidTransaction]]:
    valid_out: list[FilteredTransaction] = []
    invalid_out: list[InvalidTransaction] = []
    seen_dates: set[str] = set()

    for exp in expenses:
        if exp.date in seen_dates:
            invalid_out.append(InvalidTransaction(
                date=exp.date,
                amount=exp.amount,
                message="Duplicate transaction",
            ))
            continue
        seen_dates.add(exp.date)

        if exp.amount < 0:
            invalid_out.append(InvalidTransaction(
                date=exp.date,
                amount=exp.amount,
                message="Negative amounts are not allowed",
            ))
            continue

        ceiling = compute_ceiling(exp.amount)
        remanent = compute_remanent(exp.amount, ceiling)
        dt = parse_dt(exp.date)

        remanent = apply_q_rules(dt, remanent, q_periods)
        remanent = apply_p_rules(dt, remanent, p_periods)

        in_k = any(k.start_dt <= dt <= k.end_dt for k in k_periods)

        valid_out.append(FilteredTransaction(
            date=exp.date,
            amount=exp.amount,
            ceiling=ceiling,
            remanent=remanent,
            inKPeriod=in_k,
        ))

    return valid_out, invalid_out


def build_dated_remanents(
    expenses: list[Expense],
    q_periods: list[QPeriod],
    p_periods: list[PPeriod],
) -> tuple[list[tuple[datetime, float]], list[Transaction], float, float]:
    dated_remanents: list[tuple[datetime, float]] = []
    valid_txns: list[Transaction] = []
    seen_dates: set[str] = set()
    total_amount = 0.0
    total_ceiling = 0.0

    for exp in expenses:
        if exp.date in seen_dates or exp.amount < 0:
            continue
        seen_dates.add(exp.date)

        ceiling = compute_ceiling(exp.amount)
        remanent = compute_remanent(exp.amount, ceiling)
        dt = parse_dt(exp.date)

        remanent = apply_q_rules(dt, remanent, q_periods)
        remanent = apply_p_rules(dt, remanent, p_periods)

        dated_remanents.append((dt, remanent))
        valid_txns.append(Transaction(
            date=exp.date, amount=exp.amount,
            ceiling=ceiling, remanent=remanent,
        ))
        total_amount += exp.amount
        total_ceiling += ceiling

    return dated_remanents, valid_txns, total_amount, total_ceiling
