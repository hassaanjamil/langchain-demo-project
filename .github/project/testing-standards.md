# Multi-Agent Testing Standards & Guidelines

You are building a modular, multi-agent Python system using **LangChain**, **LangGraph**, **LangSmith**, **Langfuse**, and **AWS Bedrock AgentCore**. Every new feature, agent node, tool, or graph update MUST adhere to the testing architecture below.

---

## 1. Core Principles & Coverage Target

- **Minimum Code Coverage:** **70%** overall statement/branch coverage enforced via `pytest-cov` (`--cov-fail-under=70`).
- **Strict Test Isolation:** Separate deterministic unit tests from network-bound integration and E2E evaluation tests using `pytest` markers (`unit`, `integration`, `e2e`).
- **Modular Verification:** Test individual sub-agents, tools, and conditional routers in isolation before testing the compiled supervisor/multi-agent graph.

---

## 2. Directory Structure & Pytest Configuration

Organize all tests mirroring the modular source tree:

```text
tests/
├── conftest.py                 # Shared fixtures (fake models, mock AgentCore payloads, InMemorySaver)
├── unit/                       # Fast, offline, deterministic (< 100ms per test)
│   ├── tools/                  # Individual tool schema & logic tests
│   ├── nodes/                  # Isolated LangGraph node state-transition tests
│   └── graphs/                 # Compiled sub-agent & supervisor routing tests with fake LLMs
├── integration/                # Live API & service boundary tests (@pytest.mark.integration)
│   ├── test_llm_tool_calls.py  # Live model tool-calling & structured output checks
│   ├── test_agentcore_http.py  # Local BedrockAgentCoreApp `/invocations` & session tests
│   └── test_observability.py   # LangSmith & Langfuse trace/callback verification
└── e2e/                        # Multi-turn trajectories & LLM-as-judge evals (@pytest.mark.e2e)
    └── test_multi_agent_evals.py
```

Configure `pyproject.toml`:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
markers = [
    "unit: Fast offline tests using deterministic mocks and fakes",
    "integration: Live API calls to LLMs, AgentCore runtime, LangSmith, or Langfuse",
    "e2e: End-to-end multi-agent trajectory and LLM-as-judge evaluations",
]
addopts = "--cov=src --cov-report=term-missing --cov-fail-under=70 -m 'not integration and not e2e'"
```

---

## 3. Testing Tiers & Implementation Standards

### Tier 1: Unit Tests (`tests/unit/`)

**Goal:** Verify graph topology, conditional edges, state reducers, tool schemas, and error handling with **zero network calls or API keys**.

- **Chat Model Fakes:** Use `GenericFakeChatModel` or `FakeListChatModel` from `langchain_core.language_models.fake_chat_models` to script deterministic `AIMessage` sequences (including `tool_calls`). Use function-scoped `pytest` fixtures so iterators reset cleanly per test.
- **Checkpointer & Memory:** Use LangGraph's `InMemorySaver` to test multi-turn state persistence, thread isolation (`thread_id`), and human-in-the-loop interrupts (`interrupt_before` / `Command(resume=...)`).
- **Sub-Agent & Supervisor Routing:** Compile each modular sub-graph independently and assert that state keys update properly and conditional edges route to the expected worker node.
- **AgentCore Entrypoint:** Test `BedrockAgentCoreApp` handler functions directly as Python functions using mocked request contexts and session IDs before containerizing.

### Tier 2: Integration Tests (`tests/integration/`)

**Goal:** Verify live model schemas, external tool bindings, observability pipelines, and local AgentCore HTTP contracts.

- **Cost & Latency Control:** Use fast, low-cost models (e.g., `gemini-3.1-flash-lite` or Haiku-class models) with `max_tokens=256` to verify tool-calling syntax and Pydantic structured outputs.
- **HTTP Replay (Optional):** Use `pytest-recording` (`@pytest.mark.vcr()`) to record and replay deterministic HTTP cassettes for external third-party APIs.
- **AgentCore Local Runtime:** Start the local server (`uv run main.py`) or use an async HTTP client (`httpx.AsyncClient`) to test `POST /invocations` with `X-Amzn-Bedrock-AgentCore-Runtime-Session-Id` headers and validate JSON/streaming responses.
- **Observability Hooks:** Verify that Langfuse (`CallbackHandler` / OpenTelemetry spans) and LangSmith tracing initialize without blocking execution or leaking credentials, using dry-run/test projects.

### Tier 3: End-to-End & Trajectory Evaluations (`tests/e2e/`)

**Goal:** Evaluate multi-agent collaboration, handoffs, and final response quality on realistic multi-turn scenarios.

- **Trajectory Assertions:** Assert on intermediate graph state transitions (`messages`, visited nodes, tool call sequence) rather than brittle exact-string matching on final LLM text.
- **LangSmith Pytest Integration:** Decorate evaluation tests with `@pytest.mark.langsmith` and log inputs, outputs, reference outputs, and custom feedback scores via `langsmith.testing` (`log_inputs`, `log_outputs`, `log_feedback`).
- **Langfuse & AgentCore Evaluations:** Attach numeric evaluation scores (e.g., task completion, routing accuracy, faithfulness) to Langfuse traces via `langfuse.score()` or run `bedrock_agentcore_starter_toolkit.Evaluation` against deployed CloudWatch/OpenTelemetry traces in CI.

---

## 4. Mandatory Coding Agent Rules

1. **No PR/Task Complete Without Unit Tests:** Every new LangGraph node, conditional edge, tool, or AgentCore wrapper must ship with corresponding `tests/unit/` tests.
2. **Test Failure Modes:** Explicitly test tool execution exceptions, invalid LLM structured outputs, max-iteration recursion limits (`recursion_limit`), and malformed AgentCore payloads.
3. **Verify Coverage Before Finishing:** Always run:
   ```bash
   pytest -m "unit" --cov=src --cov-fail-under=70
   ```
   Ensure all unit tests pass and coverage meets or exceeds **70%** before concluding any task.
