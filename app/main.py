from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import transactions, returns

app = FastAPI(
    title="BlackRock Self-Saving Retirement API",
    description="Automated micro-savings retirement system with NPS and Index Fund options.",
    version="1.0.0",
)

app.include_router(transactions.router)
app.include_router(returns.router)


@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )


@app.get("/health")
def health():
    return {"status": "ok"}
