from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from agentcore_dev_workflow import mock_data
from agentcore_dev_workflow.models import ReviewRequest, ReviewResponse
from agentcore_dev_workflow.runtime import PRReviewRuntime


runtime = PRReviewRuntime()
app = FastAPI(title="AgentCore Dev Workflow Runtime", version="0.1.0")
BASE_DIR = Path(__file__).resolve().parent
UI_DIR = BASE_DIR / "ui"
app.mount("/assets", StaticFiles(directory=UI_DIR), name="assets")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/ui")


@app.get("/ui", response_class=HTMLResponse, include_in_schema=False)
def ui() -> HTMLResponse:
    return HTMLResponse((UI_DIR / "index.html").read_text(encoding="utf-8"))


@app.post("/agent/review", response_model=ReviewResponse)
def review_pull_request(request: ReviewRequest) -> ReviewResponse:
    return runtime.review(request)


@app.get("/agent/examples")
def examples() -> list[dict]:
    return [
        {
            "label": "Risky retry/cache PR",
            "request": {
                "request_id": "req-pr-100",
                "pull_request_id": "pr_100",
                "repository": "acme/platform",
                "review_goal": "Provide a risk-focused PR review",
                "reviewer_profile": "senior_backend_reviewer",
            },
        },
        {
            "label": "Low-risk formatter PR",
            "request": {
                "request_id": "req-pr-101",
                "pull_request_id": "pr_101",
                "repository": "acme/platform",
                "review_goal": "Provide a risk-focused PR review",
                "reviewer_profile": "senior_backend_reviewer",
            },
        },
    ]
