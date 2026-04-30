from agentcore_dev_workflow.models import ReviewRequest
from agentcore_dev_workflow.runtime import PRReviewRuntime


def test_pr_review_uses_tools_and_returns_grounded_findings() -> None:
    runtime = PRReviewRuntime()
    response = runtime.review(
        ReviewRequest(
            request_id="req-pr-100",
            pull_request_id="pr_100",
            repository="acme/platform",
        )
    )
    assert response.status == "completed"
    assert response.recommendation == "changes_requested"
    assert len(response.findings) >= 1
    assert response.guardrails.grounded_in_diff is True
    assert [entry.tool for entry in response.explainability.tool_trace] == [
        "get_pull_request",
        "search_review_guidelines",
    ]


def test_missing_pr_blocks_with_context_guardrail() -> None:
    runtime = PRReviewRuntime()
    response = runtime.review(
        ReviewRequest(
            request_id="req-missing",
            pull_request_id="pr_missing",
            repository="acme/platform",
        )
    )
    assert response.status == "blocked"
    assert response.recommendation == "needs_more_context"
    assert response.guardrails.insufficient_context is True
