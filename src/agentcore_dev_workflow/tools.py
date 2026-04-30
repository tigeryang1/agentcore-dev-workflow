from __future__ import annotations

from copy import deepcopy

from agentcore_dev_workflow import mock_data


class GatewayToolAdapter:
    def get_pull_request(self, pull_request_id: str) -> dict:
        pr = mock_data.PULL_REQUESTS.get(pull_request_id)
        if not pr:
            return {
                "success": False,
                "error": {
                    "code": "PR_NOT_FOUND",
                    "message": f"Pull request {pull_request_id} was not found.",
                },
            }
        return {"success": True, "data": deepcopy(pr)}

    def search_review_guidelines(self, query: str) -> dict:
        lowered = query.lower()
        results = [
            item
            for item in mock_data.GUIDELINES
            if item["topic"] in lowered or any(word in item["text"].lower() for word in lowered.split())
        ]
        if not results:
            results = mock_data.GUIDELINES[:1]
        return {"success": True, "data": {"results": deepcopy(results[:3])}}
