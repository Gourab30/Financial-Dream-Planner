from pathlib import Path
import sqlite3
from fastapi import FastAPI, HTTPException, Depends, Response
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, SecretStr
from src import storage
from src.advisor import get_advisor_note, local_note
from src.planner import FinancialPlanner
from src.rag.rag_engine import RAGEngine
from src.schemas import PlanRequest, PlanResponse, ScenarioRequest
from src.scenario_simulator import compare
from src.report_generator import report

app = FastAPI(title="DreamLedger AI V2")
planner = FinancialPlanner()
rag = RAGEngine()


@app.middleware("http")
async def privacy_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path not in {"/", "/app.js", "/styles.css"}:
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def validation(_, exc):
    return JSONResponse(
        status_code=422,
        content={
            "detail": " | ".join(f"{e['loc'][-1]}: {e['msg']}" for e in exc.errors())
        },
    )


@app.exception_handler(ValueError)
async def invalid(_, exc):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/cities")
@app.get("/options")
def options():
    return planner.salary_predictor.options()


@app.get("/model/performance")
def metrics():
    return planner.salary_predictor.artifact["report"]


@app.post("/plan", response_model=PlanResponse)
def plan(request: PlanRequest):
    return planner.calculate(request)


@app.post("/plan/advice")
def advice(request: PlanRequest, allow_groq: bool = False):
    result = plan(request)
    result["ai_advisor_feedback"] = (
        get_advisor_note(result) if allow_groq else local_note(result)
    )
    return result


@app.post("/scenario")
def scenario(request: ScenarioRequest):
    return compare(planner, request)


class Loan(BaseModel):
    principal: float = Field(gt=0, le=1e10)
    annual_rate: float = Field(ge=0, le=1)
    months: int = Field(ge=1, le=600)


@app.post("/emi")
def emi(request: Loan):
    return {"emi": planner.calculator.calculate_emi(**request.model_dump())}


@app.post("/report")
def pdf(request: PlanRequest):
    return Response(
        report(request, plan(request)),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=dreamledger.pdf"},
    )


class Question(BaseModel):
    query: str = Field(min_length=1, max_length=600)


@app.post("/rag/query")
def query(request: Question):
    return rag.answer(request.query)


class Credentials(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_.@+-]{3,80}$")
    password: SecretStr = Field(min_length=12, max_length=256)


@app.post("/auth/register", status_code=201)
def register(body: Credentials):
    try:
        storage.register(body.username, body.password.get_secret_value())
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Username unavailable")
    return {"registered": True}


@app.post("/auth/login")
def login(body: Credentials):
    token = storage.login(body.username, body.password.get_secret_value())
    if not token:
        raise HTTPException(401, "Invalid credentials")
    return {"token": token, "expires_in": 86400}


def current(auth=Depends(HTTPBearer())):
    uid = storage.owner(auth.credentials)
    if not uid:
        raise HTTPException(401, "Please sign in again")
    return uid


@app.post("/auth/logout")
def logout(auth=Depends(HTTPBearer())):
    storage.logout(auth.credentials)


@app.delete("/account")
def remove(uid=Depends(current)):
    storage.delete_account(uid)


@app.post("/plans", status_code=201)
def save(body: PlanRequest, uid=Depends(current)):
    plan(body)
    return {"id": storage.save(uid, body.model_dump())}


@app.get("/plans")
def saved(uid=Depends(current)):
    return storage.plans(uid)


@app.get("/plans/{i}")
def retrieve(i: int, uid=Depends(current)):
    rows = storage.plans(uid, i)
    if not rows:
        raise HTTPException(404, "Plan unavailable")
    return rows[0]


@app.delete("/plans/{i}")
def delete(i: int, uid=Depends(current)):
    if not storage.delete_plan(uid, i):
        raise HTTPException(404, "Plan unavailable")


app.mount("/", StaticFiles(directory=Path(__file__).parent / "frontend", html=True))

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
