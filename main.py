"""FastAPI: єдиний сервер для моделі та вебінтерфейсу."""
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from experiments import budget_curve, optimize, run_experiments, run_scenarios
from model import simulate

STATIC_DIR = Path(__file__).resolve().parent / "static"
app = FastAPI(
    title="Digital Research Lab",
    description="Навчальна модель системи опрацювання наукових джерел.",
    version="0.3.0",
)


class SimulationRequest(BaseModel):
    """Параметри одного експерименту: лише цілі JSON-числа."""
    model_config = ConfigDict(extra="forbid", strict=True)
    days: int = Field(ge=1, le=30, examples=[10])
    arrivals: int = Field(ge=1, le=20, examples=[12])
    c1: int = Field(ge=1, le=20, examples=[8])
    c2: int = Field(ge=1, le=20, examples=[5])
    c3: int = Field(ge=1, le=20, examples=[7])


def parse_budget(value):
    # Query-параметри HTTP є текстом; приймаємо лише запис цілого числа.
    if isinstance(value, str) and value.isascii() and value.isdecimal() and len(value) <= 2:
        return int(value)
    if type(value) is int:
        return value
    raise ValueError("Бюджет має бути цілим числом від 12 до 36")


Budget = Annotated[int, BeforeValidator(parse_budget), Query(ge=12, le=36)]


@app.get("/api/health", tags=["Лабораторія"], summary="Перевірка працездатності")
def health():
    return {"status": "ok"}


@app.post("/api/simulate", tags=["Лабораторія"], summary="Одиничний експеримент")
def simulate_endpoint(parameters: SimulationRequest):
    return simulate(**parameters.model_dump())


@app.get("/api/scenarios", tags=["Лабораторія"], summary="П'ять контрольних сценаріїв")
def scenarios_endpoint():
    return run_scenarios()


@app.get("/api/experiments", tags=["Лабораторія"], summary="729 конфігурацій та крива бюджету")
def experiments_endpoint():
    rows = run_experiments()
    return {"count": len(rows), "configurations": rows, "budget_curve": budget_curve()}


@app.get("/api/optimize", tags=["Лабораторія"], summary="Оптимізація за бюджетом")
def optimize_endpoint(budget: Budget = 24):
    return optimize(budget)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")


# Не монтуємо статику на /, щоб не перекривати API та Swagger.
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
