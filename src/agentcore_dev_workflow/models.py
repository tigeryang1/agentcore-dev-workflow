from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ReviewRequest(BaseModel):
    request_id: str
    pull_request_id: str
    repository: str
    review_goal: str = "Provide a risk-focused PR review"
    reviewer_profile: str = "senior_backend_reviewer"


class Finding(BaseModel):
    severity: Literal["high", "medium", "low"]
    file_path: str
    title: str
    evidence: str
    suggested_fix: str


class GuardrailSummary(BaseModel):
    grounded_in_diff: bool
    insufficient_context: bool
    finding_limit_applied: bool


class ToolTraceEntry(BaseModel):
    tool: str
    reason: str
    details: dict[str, Any] = Field(default_factory=dict)


class Explainability(BaseModel):
    summary: str
    decision_trace: list[str] = Field(default_factory=list)
    tool_trace: list[ToolTraceEntry] = Field(default_factory=list)


class ReviewResponse(BaseModel):
    request_id: str
    status: Literal["completed", "blocked"]
    recommendation: Literal["approved", "changes_requested", "needs_more_context"]
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    guardrails: GuardrailSummary
    explainability: Explainability
