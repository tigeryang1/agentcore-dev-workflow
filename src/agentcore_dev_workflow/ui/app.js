const state = {
  examples: [],
};

function byId(id) {
  return document.getElementById(id);
}

async function fetchJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `HTTP ${response.status}`);
  }
  return response.json();
}

function setJson(id, value) {
  byId(id).textContent = value ? JSON.stringify(value, null, 2) : "";
}

function renderSummary(response) {
  const card = byId("summaryCard");
  if (!response) {
    card.className = "summary-card empty";
    card.textContent = "Run a review request to see the result.";
    return;
  }
  card.className = "summary-card";
  card.innerHTML = `
    <span class="pill ${response.recommendation}">${response.recommendation}</span>
    <h3>${response.status}</h3>
    <p>${response.summary}</p>
    <p><strong>Grounded in diff:</strong> ${response.guardrails.grounded_in_diff}</p>
    <p><strong>Insufficient context:</strong> ${response.guardrails.insufficient_context}</p>
  `;
}

function renderFindings(response) {
  const container = byId("findingsList");
  if (!response || !response.findings.length) {
    container.className = "stack empty";
    container.textContent = "No findings yet.";
    return;
  }
  container.className = "stack";
  container.innerHTML = "";
  for (const finding of response.findings) {
    const card = document.createElement("article");
    card.className = "finding-card";
    card.innerHTML = `
      <span class="pill">${finding.severity}</span>
      <h3>${finding.title}</h3>
      <p><strong>File:</strong> ${finding.file_path}</p>
      <p><strong>Evidence:</strong> ${finding.evidence}</p>
      <p><strong>Suggested fix:</strong> ${finding.suggested_fix}</p>
    `;
    container.appendChild(card);
  }
}

async function loadExamples() {
  state.examples = await fetchJson("/agent/examples");
  const select = byId("exampleSelect");
  select.innerHTML = "";
  for (const item of state.examples) {
    const option = document.createElement("option");
    option.value = item.label;
    option.textContent = item.label;
    select.appendChild(option);
  }
}

function loadSelectedExample() {
  const selected = state.examples.find((item) => item.label === byId("exampleSelect").value) || state.examples[0];
  if (!selected) {
    return;
  }
  const request = selected.request;
  byId("requestId").value = request.request_id;
  byId("pullRequestId").value = request.pull_request_id;
  byId("repository").value = request.repository;
  byId("reviewGoal").value = request.review_goal;
  byId("reviewerProfile").value = request.reviewer_profile;
}

function buildPayload() {
  return {
    request_id: byId("requestId").value.trim(),
    pull_request_id: byId("pullRequestId").value.trim(),
    repository: byId("repository").value.trim(),
    review_goal: byId("reviewGoal").value,
    reviewer_profile: byId("reviewerProfile").value.trim(),
  };
}

async function runReview() {
  const payload = buildPayload();
  const response = await fetchJson("/agent/review", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  renderSummary(response);
  renderFindings(response);
  setJson("traceJson", response.explainability);
  setJson("responseJson", response);
}

async function init() {
  await loadExamples();
  loadSelectedExample();
  byId("loadExampleBtn").addEventListener("click", loadSelectedExample);
  byId("exampleSelect").addEventListener("change", loadSelectedExample);
  byId("runBtn").addEventListener("click", runReview);
}

init().catch((error) => {
  renderSummary({
    status: "error",
    recommendation: "needs_more_context",
    summary: error.message,
    guardrails: { grounded_in_diff: false, insufficient_context: true, finding_limit_applied: false },
    findings: [],
  });
});
