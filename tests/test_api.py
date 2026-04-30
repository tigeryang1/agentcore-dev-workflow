from fastapi.testclient import TestClient

from agentcore_dev_workflow.api import app


client = TestClient(app)


def test_healthz() -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_review_endpoint() -> None:
    response = client.post(
        "/agent/review",
        json={
            "request_id": "req-pr-100",
            "pull_request_id": "pr_100",
            "repository": "acme/platform",
            "review_goal": "Provide a risk-focused PR review",
            "reviewer_profile": "senior_backend_reviewer",
        },
    )
    body = response.json()
    assert response.status_code == 200
    assert body["recommendation"] == "changes_requested"
    assert len(body["explainability"]["tool_trace"]) == 2


def test_ui_route_serves_console() -> None:
    response = client.get("/ui")
    assert response.status_code == 200
    assert "AgentCore PR Review Console" in response.text


def test_examples_endpoint() -> None:
    response = client.get("/agent/examples")
    assert response.status_code == 200
    body = response.json()
    assert any(item["request"]["pull_request_id"] == "pr_100" for item in body)
