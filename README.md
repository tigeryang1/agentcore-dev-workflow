# AgentCore Dev Workflow Mini-Agent

Standalone implementation of the assignment requirements:

- AgentCore-style runtime service for PR review
- AgentCore-style gateway MCP server exposing concrete tools
- tool-backed PR review workflow
- guardrails and explainability
- runnable examples

## What it does

The runtime accepts a PR review request, fetches mock PR data through the gateway tool adapter, applies review heuristics, and returns:

- summary
- findings
- recommendation
- guardrail decisions
- explainability trace
- tool call trace

## Implemented MCP tools

The gateway MCP server exposes these tools:

- `get_pull_request`
  - returns PR metadata, changed files, and diffs from mock data
- `search_review_guidelines`
  - returns internal review policies and heuristics relevant to the PR

The runtime always calls at least one tool during the workflow. In the normal path it calls both tools.

## Guardrails

The runtime will not:

- approve or block a PR without PR data
- invent files or findings not grounded in changed diffs
- emit more than 5 findings
- emit destructive recommendations without evidence

It also marks low-confidence outputs when:

- no changed files are present
- diffs are incomplete
- the review is driven mostly by metadata instead of code evidence

## Project layout

```text
agentcore-dev-workflow/
  examples/
    input.json
    output.json
  src/agentcore_dev_workflow/
    api.py
    gateway_mcp.py
    mock_data.py
    models.py
    runtime.py
    tools.py
  tests/
```

## Install

```powershell
cd C:\Users\tiger\project\agentcore-dev-workflow
C:\Users\tiger\project\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Run the runtime service

```powershell
cd C:\Users\tiger\project\agentcore-dev-workflow
C:\Users\tiger\project\.venv\Scripts\python.exe -m uvicorn agentcore_dev_workflow.api:app --host 127.0.0.1 --port 8092
```

### Open the UI

After starting the runtime service, open:

- [http://127.0.0.1:8092/ui](http://127.0.0.1:8092/ui)

The UI includes:

- PR review request form
- example request switcher
- findings list
- explainability trace
- raw JSON output

## Invoke the runtime

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8092/agent/review" `
  -ContentType "application/json" `
  -InFile "C:\Users\tiger\project\agentcore-dev-workflow\examples\input.json"
```

## Run the MCP gateway server

```powershell
cd C:\Users\tiger\project\agentcore-dev-workflow
C:\Users\tiger\project\.venv\Scripts\python.exe -m agentcore_dev_workflow.gateway_mcp
```

## Example files

- Input: [examples/input.json](examples/input.json)
- Output: [examples/output.json](examples/output.json)

## Run tests

```powershell
cd C:\Users\tiger\project\agentcore-dev-workflow
C:\Users\tiger\project\.venv\Scripts\python.exe -m pytest
```

## Tradeoffs

- I did not find a visible `AgentCore` starter repo in this workspace, so I implemented the assignment as a standalone project with the same runtime-plus-gateway shape.
- The review workflow is deterministic and heuristic-based rather than LLM-driven. That keeps it testable and self-contained, but it is less flexible than a production agent.
- The MCP gateway uses mock PR and guideline data in-process. That demonstrates tool orchestration, guardrails, and explainability without external services or secrets.
