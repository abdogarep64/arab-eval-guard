"""Optional local dashboard and REST interface, sharing the SDK rules."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

from . import evaluate


class Sample(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    response: str = Field(max_length=50_000)
    dialect: str = Field(default="msa", max_length=32)


app = FastAPI(title="Arabic Eval Guard", version="0.2.0")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard() -> str:
    return Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8")


@app.post("/v1/evaluate")
def evaluate_sample(sample: Sample) -> dict:
    try:
        return dict(evaluate(sample.response, sample.dialect))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
