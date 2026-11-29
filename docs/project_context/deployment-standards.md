# Deployment & Infrastructure Guidelines: Modular Multi-Agent System

**Stack:** Python 3.12+ | LangChain & LangGraph | AWS Bedrock AgentCore | Langfuse

---

## 1. Core Architectural & Modularity Rules

1. **Decouple Graph Logic from Infrastructure:**
   - Keep LangGraph definitions (`StateGraph`, nodes, edges, tools) completely agnostic of AWS runtime wrappers.
   - Expose compiled graphs or factory functions (`build_supervisor_graph() -> CompiledStateGraph`) from pure Python modules so they can be tested locally, deployed to AgentCore Runtime, or run via `langgraph dev` without code rewrites.
2. **Modular Subgraph Isolation:**
   - Implement each specialized worker agent as an isolated module with its own `TypedDict` / Pydantic state schema and minimized toolset to prevent context bloat.
   - Compose workers into a parent Supervisor/Router graph via compiled subgraphs (monolithic deployment) or `RemoteGraph` / A2A endpoints (distributed deployment).
3. **Standardized Directory Layout:**

   ```text
   ├── app/
   │   ├── main.py                # BedrockAgentCoreApp entrypoint
   │   ├── config.py              # Pydantic Settings (env validation)
   │   ├── graphs/
   │   │   ├── supervisor.py      # Top-level orchestrator graph
   │   │   └── workers/           # Isolated subagent graphs
   │   ├── tools/                 # MCP clients & @tool definitions
   │   └── memory/                # Checkpointer & Store factories
   ├── agentcore/                 # AgentCore CLI / CDK / IaC configs
   ├── tests/                     # Unit & trajectory evaluation tests
   ├── pyproject.toml             # uv-managed dependencies (arm64 compatible)
   └── langgraph.json             # Optional: LangGraph Studio / local dev server
   ```

---

## 2. AWS Bedrock AgentCore Runtime Standards

1. **Entrypoint Contract (`app/main.py`):**
   - Wrap execution using `BedrockAgentCoreApp` from the `bedrock-agentcore` SDK and decorate the handler with `@app.entrypoint`.
   - Support asynchronous execution (`async def`) and yield streaming chunks via `graph.astream(..., stream_mode="values")` or `"updates"`.
   - Always extract `session_id` (mapped to LangGraph `thread_id`) and `actor_id` from the incoming payload/context.
2. **Packaging & Compute:**
   - Target **`arm64` architecture** when building deployment artifacts or Docker images for AgentCore Runtime.
   - Use `uv` and `pyproject.toml` for deterministic dependency resolution. Exclude `__pycache__`, `.venv`, and local test artifacts from `.zip` bundles.
   - Never hardcode AWS credentials or model IDs. Use `init_chat_model(..., model_provider="bedrock_converse")` with IAM Execution Roles.
3. **AgentCore Tools & Sandboxes:**
   - Prefer managed [Amazon Bedrock AgentCore](https://docs.langchain.com/oss/python/integrations/providers/aws) toolkits (`create_code_interpreter_toolkit`, `create_web_search_toolkit`) via `langchain-aws` over unauthenticated third-party scrapers, and always invoke `.cleanup()` / `.close()` in `finally` blocks.

---

## 3. State Persistence & Memory Management

1. **No In-Memory Checkpointers in Production:**
   - Never deploy `MemorySaver()` to AgentCore; container lifecycles are ephemeral and stateless across cold starts.
2. **AgentCore Memory Integration:**
   - Use `langgraph-checkpoint-aws` to back graphs with managed AgentCore Memory:
     - **Short-Term Checkpointing (Thread State):** Bind `AgentCoreMemorySaver` to `graph_builder.compile(checkpointer=...)` using `configurable={"thread_id": session_id}`.
     - **Long-Term Cross-Session Memory:** Bind `AgentCoreMemoryStore` to `graph_builder.compile(store=...)` for user preferences and shared facts.

---

## 4. Observability & Tracing (Langfuse)

Because AgentCore Runtime automatically injects AWS Distro for OpenTelemetry (ADOT) by default, telemetry routing must be explicitly configured to avoid conflicts or dropped spans:

1. **Mode A: OpenTelemetry -> Langfuse (Recommended for Unified AWS + LLM Tracing):**
   - Set `"DISABLE_ADOT_OBSERVABILITY": "true"` (or `disable_otel=True` in toolkit launch) when routing OpenTelemetry traces directly to Langfuse's `/api/public/otel` endpoint.
   - Initialize Langfuse / OTEL exporters _before_ instantiating LangChain models or compiling LangGraph objects.
   - Propagate `trace_id`, `session_id`, and `user_id` metadata into LangGraph `RunnableConfig(metadata={...})` so subagent calls nest cleanly under a single parent trace.
2. **Mode B: Native Langfuse Callbacks (local & `langgraph dev`):**
   - Pass the callbacks from `langfuse_callbacks()` (`src/observability.py`) via `config={"callbacks": ...}` at the root invocation. Configure with `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_BASE_URL`.
   - Call `shutdown_langfuse()` before short-lived processes exit so queued traces are flushed.
3. **Rule on Co-existence:**
   - Never run ADOT auto-instrumentation and Langfuse OTEL exporters simultaneously without explicit span filtering, as duplicate instrumentation inflates latency and memory overhead. Control active backends via feature flags in `config.py`.

---

## 5. Security, Secrets & CI/CD Guardrails

1. **Secrets Management:**
   - Store `LANGFUSE_SECRET_KEY` and `LANGFUSE_PUBLIC_KEY` in **AWS Secrets Manager** or SSM Parameter Store; inject them into AgentCore Runtime environment variables at deploy time.
2. **Least-Privilege IAM:**
   - Scope the AgentCore Execution Role strictly to required `bedrock:InvokeModel*` ARNs, specific AgentCore Memory resources, and CloudWatch Logs.
3. **Local Verification Before Deploy:**
   - Coding agents must verify every graph change locally by running `uv run app/main.py` and sending a test `POST` request to `http://localhost:8080/invocations` before executing `agentcore deploy` or `agentcore launch`.
