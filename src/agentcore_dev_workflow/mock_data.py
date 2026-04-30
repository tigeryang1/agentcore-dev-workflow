from __future__ import annotations


PULL_REQUESTS = {
    "pr_100": {
        "pull_request_id": "pr_100",
        "repository": "acme/platform",
        "title": "Add retry path for MCP gateway failures",
        "description": "Adds retry logic and cache fallback for PR review gateway calls.",
        "changed_files": [
            {
                "path": "runtime/reviewer.py",
                "diff": """
+        try:
+            pr_payload = gateway.fetch_pull_request(pr_id)
+        except Exception:
+            pr_payload = cache.get("last_pr_payload")
+
+        if pr_payload:
+            return pr_payload
                """.strip(),
            },
            {
                "path": "README.md",
                "diff": """
+Added retry documentation for gateway failures.
                """.strip(),
            },
        ],
    },
    "pr_101": {
        "pull_request_id": "pr_101",
        "repository": "acme/platform",
        "title": "Refactor comment formatter",
        "description": "Pure formatting cleanup in the PR comment renderer.",
        "changed_files": [
            {
                "path": "runtime/comment_formatter.py",
                "diff": """
- return f"{title}: {body}"
+ return f"{title}\\n\\n{body}"
                """.strip(),
            }
        ],
    },
}


GUIDELINES = [
    {
        "id": "guide_error_handling",
        "topic": "error handling",
        "text": "Flag broad exception handling around external tool calls when it hides underlying failures or changes control flow silently.",
    },
    {
        "id": "guide_cache_validation",
        "topic": "cache safety",
        "text": "Fallback cache reads must verify identity and freshness before using cached records for active requests.",
    },
    {
        "id": "guide_low_risk_docs",
        "topic": "docs",
        "text": "Documentation-only changes are low risk unless they change operational runbooks or secrets handling.",
    },
]
