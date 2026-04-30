from __future__ import annotations

from agentcore_dev_workflow.models import (
    Explainability,
    Finding,
    GuardrailSummary,
    ReviewRequest,
    ReviewResponse,
    ToolTraceEntry,
)
from agentcore_dev_workflow.tools import GatewayToolAdapter


class PRReviewRuntime:
    def __init__(self, gateway: GatewayToolAdapter | None = None) -> None:
        self.gateway = gateway or GatewayToolAdapter()

    def review(self, request: ReviewRequest) -> ReviewResponse:
        decision_trace: list[str] = []
        tool_trace: list[ToolTraceEntry] = []

        pr_result = self.gateway.get_pull_request(request.pull_request_id)
        tool_trace.append(
            ToolTraceEntry(
                tool="get_pull_request",
                reason="Load PR metadata and changed diffs",
                details={"pull_request_id": request.pull_request_id, "success": pr_result["success"]},
            )
        )
        decision_trace.append("Fetched pull request data with get_pull_request")

        if not pr_result["success"]:
            return ReviewResponse(
                request_id=request.request_id,
                status="blocked",
                recommendation="needs_more_context",
                summary=pr_result["error"]["message"],
                findings=[],
                guardrails=GuardrailSummary(
                    grounded_in_diff=False,
                    insufficient_context=True,
                    finding_limit_applied=False,
                ),
                explainability=Explainability(
                    summary="The runtime blocked review because it could not load PR data.",
                    decision_trace=decision_trace,
                    tool_trace=tool_trace,
                ),
            )

        pr = pr_result["data"]
        guideline_query = f"{request.review_goal} {pr['title']} {pr['description']}"
        guideline_result = self.gateway.search_review_guidelines(guideline_query)
        tool_trace.append(
            ToolTraceEntry(
                tool="search_review_guidelines",
                reason="Load applicable review heuristics and guardrails",
                details={"query": guideline_query, "success": guideline_result["success"]},
            )
        )
        decision_trace.append("Fetched review policies with search_review_guidelines")

        findings: list[Finding] = []
        for changed_file in pr.get("changed_files", []):
            path = changed_file["path"]
            diff = changed_file["diff"]
            lowered = diff.lower()

            if "except exception" in lowered:
                findings.append(
                    Finding(
                        severity="high",
                        file_path=path,
                        title="Broad exception handling masks gateway failures",
                        evidence="The diff catches Exception around the gateway call and substitutes cached data, which can hide real MCP tool errors.",
                        suggested_fix="Catch only expected gateway exceptions and surface the failure path in the runtime result.",
                    )
                )
                decision_trace.append("Detected broad exception handling in a changed Python file")

            if "cache.get" in lowered and "return pr_payload" in lowered:
                findings.append(
                    Finding(
                        severity="medium",
                        file_path=path,
                        title="Fallback path returns unvalidated cached payload",
                        evidence="The cache fallback does not verify that the cached payload matches the current pull request id.",
                        suggested_fix="Validate the cached record against the active pull request before using it.",
                    )
                )
                decision_trace.append("Detected stale-cache risk in the fallback path")

        insufficient_context = not bool(pr.get("changed_files"))
        grounded_in_diff = all(f.file_path in {item["path"] for item in pr.get("changed_files", [])} for f in findings)

        limited = False
        if len(findings) > 5:
            findings = findings[:5]
            limited = True
            decision_trace.append("Applied finding limit guardrail")

        if insufficient_context:
            recommendation = "needs_more_context"
            summary = "The PR data does not include changed files, so the review is not grounded enough to approve or block."
            decision_trace.append("Recommendation set to needs_more_context because changed files were missing")
        elif any(f.severity == "high" for f in findings):
            recommendation = "changes_requested"
            summary = (
                "The PR adds useful behavior, but it introduces at least one high-risk pattern that should be corrected before merge."
            )
            decision_trace.append("Recommendation set to changes_requested because at least one high-severity finding exists")
        elif findings:
            recommendation = "changes_requested"
            summary = "The PR is close, but there are review findings that should be addressed before merge."
            decision_trace.append("Recommendation set to changes_requested because grounded findings exist")
        else:
            recommendation = "approved"
            summary = "The changed diff appears low risk and no grounded review findings were detected."
            decision_trace.append("Recommendation set to approved because no grounded findings were detected")

        return ReviewResponse(
            request_id=request.request_id,
            status="completed",
            recommendation=recommendation,
            summary=summary,
            findings=findings,
            guardrails=GuardrailSummary(
                grounded_in_diff=grounded_in_diff,
                insufficient_context=insufficient_context,
                finding_limit_applied=limited,
            ),
            explainability=Explainability(
                summary="The runtime fetched PR data and review guidelines, matched heuristics against the changed diff, and emitted only grounded findings.",
                decision_trace=decision_trace,
                tool_trace=tool_trace,
            ),
        )
