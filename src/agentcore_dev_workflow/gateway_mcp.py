from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from agentcore_dev_workflow.tools import GatewayToolAdapter


adapter = GatewayToolAdapter()
mcp = FastMCP(
    name="AgentCore Gateway MCP",
    instructions=(
        "Use this gateway to load pull request data and review guidelines for the PR review workflow."
    ),
)


@mcp.tool()
def get_pull_request(pull_request_id: str) -> dict:
    return adapter.get_pull_request(pull_request_id)


@mcp.tool()
def search_review_guidelines(query: str) -> dict:
    return adapter.search_review_guidelines(query)


if __name__ == "__main__":
    mcp.run()
