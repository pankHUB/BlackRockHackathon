from fastapi import APIRouter
from app.models.schemas import (
    ParseRequest, ParseResponse,
    ValidatorRequest, ValidatorResponse,
    FilterRequest, FilterResponse,
)
from app.services.transaction_service import (
    parse_transactions,
    validate_transactions,
    filter_transactions,
)

router = APIRouter(prefix="/blackrock/challenge/v1/transactions")


@router.post(":parse", response_model=ParseResponse)
def parse(expenses: ParseRequest):
    return parse_transactions(expenses)


@router.post(":validator", response_model=ValidatorResponse)
def validator(body: ValidatorRequest):
    valid, invalid = validate_transactions(body.transactions, body.wage)
    return ValidatorResponse(valid=valid, invalid=invalid)


@router.post(":filter", response_model=FilterResponse)
def filter_txns(body: FilterRequest):
    valid, invalid = filter_transactions(
        body.transactions, body.q, body.p, body.k, body.wage
    )
    return FilterResponse(valid=valid, invalid=invalid)
