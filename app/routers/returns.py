import os
import threading
import time

import psutil
from fastapi import APIRouter

from app.models.schemas import ReturnsRequest, ReturnsResponse, PerformanceResponse
from app.services.returns_service import calculate_returns

router = APIRouter(prefix="/blackrock/challenge/v1")

_START_TIME = time.time()


@router.post("/returns:nps", response_model=ReturnsResponse)
def returns_nps(body: ReturnsRequest):
    return calculate_returns(
        expenses=body.transactions,
        q_periods=body.q,
        p_periods=body.p,
        k_periods=body.k,
        age=body.age,
        wage=body.wage,
        inflation=body.inflation,
        mode="nps",
    )


@router.post("/returns:index", response_model=ReturnsResponse)
def returns_index(body: ReturnsRequest):
    return calculate_returns(
        expenses=body.transactions,
        q_periods=body.q,
        p_periods=body.p,
        k_periods=body.k,
        age=body.age,
        wage=body.wage,
        inflation=body.inflation,
        mode="index",
    )


@router.get("/performance", response_model=PerformanceResponse)
def performance():
    elapsed = time.time() - _START_TIME
    hours, remainder = divmod(int(elapsed), 3600)
    minutes, seconds = divmod(remainder, 60)
    millis = int((elapsed - int(elapsed)) * 1000)
    uptime_str = f"{hours:02}:{minutes:02}:{seconds:02}.{millis:03}"

    process = psutil.Process(os.getpid())
    mem_mb = process.memory_info().rss / (1024 * 1024)

    return PerformanceResponse(
        time=uptime_str,
        memory=f"{mem_mb:.2f} MB",
        threads=threading.active_count(),
    )
