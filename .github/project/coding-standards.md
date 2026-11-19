# Multi-Agent Engineering Standards (LangGraph + AWS AgentCore)

You are building a modular, production-grade multi-agent system in Python 3.11+ using LangChain, LangGraph, AWS Bedrock AgentCore, LangSmith, and Langfuse. Strictly follow these architectural, coding, and observability rules.

## 1. Repository & Modularity Architecture

Enforce strict separation between graph orchestration, sub-agent logic, tools, state schemas, and AWS deployment entrypoints:

- `src/state/`: Pydantic v2 models and `TypedDict` state definitions with explicit reducers (e.g., `Annotated[list[AnyMessage], add_messages]`). Never use untyped `dict` for graph state.
- `src/agents/<agent_name>/`: Self-contained sub-agent modules. Each folder must contain:
  - `graph.py`: Compiles and returns an isolated `StateGraph` (sub-graph) with its own scoped state schema to prevent context bloat across agents.
  - `nodes.py`: Pure async node functions (`async def node_name(state: AgentState, config: RunnableConfig) -> dict:`).
  - `prompts.py`: System/user prompt templates (fetched from Langfuse/LangSmith prompt management with local fallback constants).
  - `tools.py`: Domain-specific tools for this agent only.
- `src/orchestrator/`: Top-level supervisor/router graph that composes sub-graphs as nodes or via handoff tools (`Command(goto=..., update=...)`).
- `src/tools/mcp/`: Model Context Protocol (MCP) and AgentCore Gateway/Browser/CodeInterpreter tool wrappers.
- `src/core/`: Shared factories for LLM initialization (`init_chat_model`), AgentCore memory checkpointers/stores, and telemetry setup.
- `app.py` (or `main.py`): Thin `BedrockAgentCoreApp` runtime entrypoint. Contains zero business logic.

## 2. LangGraph & Multi-Agent Patterns

- **Async First**: Every graph node, tool, and model call must be `async` (`ainvoke`, `astream`). Never block the event loop with synchronous I/O.
- **State Isolation & Handoffs**: Sub-agents must operate on minimal, domain-specific state schemas and pass only synthesized summaries—not raw tool-call bloat—back to the parent supervisor state.
- **Structured Outputs**: Use `llm.with_structured_output(PydanticModel)` for all routing decisions, supervisor plans, and inter-agent contracts. Never parse raw LLM strings with regex.
- **Deterministic Routing**: Prefer `Command` objects or explicit conditional edge functions returning `Literal["node_a", "node_b", "__end__"]` for type-safe graph transitions.
- **Tool Hygiene**: Every `@tool` function must have strict Pydantic `args_schema`, clear docstrings (used by the LLM), and return structured strings or JSON—never raise unhandled exceptions (catch and return error messages so the agent can self-correct).

## 3. AWS Bedrock AgentCore Integration

- **Runtime Entrypoint**: Wrap execution in `BedrockAgentCoreApp` from `bedrock_agentcore.runtime` using `@app.entrypoint`.
- **Session & Actor Mapping**: Always extract `session_id` (maps to LangGraph `thread_id`) and `actor_id` from the AgentCore payload/context and pass them via `config={"configurable": {"thread_id": session_id, "actor_id": actor_id}}`.
- **Persistence (Memory)**: Never compile production graphs without a checkpointer. Use `AgentCoreMemorySaver` (short-term turn checkpoints) and `AgentCoreMemoryStore` (long-term cross-session memory) from `langgraph-checkpoint-aws`.
- **Managed Tool Cleanup**: When using `create_browser_toolkit` or `create_code_interpreter_toolkit` from `langchain_aws.tools`, always wrap execution in `try...finally` to call `await toolkit.cleanup()`.

## 4. Dual Observability (LangSmith & Langfuse on AgentCore)

- **No Hardcoded Secrets**: Load all keys (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`, `LANGCHAIN_API_KEY`) from environment variables / AWS Secrets Manager.
- **OpenTelemetry (OTEL) Conflict Prevention**: AgentCore Runtime runs under `opentelemetry-instrument` (ADOT) by default.
  - When routing primary OTEL traces to **Langfuse** via `/api/public/otel`, configure AgentCore deployment with `disable_otel=True` (or configure the OTLP exporter before initializing any LangChain/LangGraph modules) to prevent duplicate/conflicting trace spans.
- **Callback Propagation**:
  - Inject Langfuse `CallbackHandler` at the top-level `graph.ainvoke(..., config={"callbacks": [langfuse_handler]})` call—LangGraph automatically propagates callbacks to all child sub-graphs, nodes, and tool calls.
  - Pass `session_id`, `user_id` (`actor_id`), and `tags` (e.g., environment, agent version) into trace metadata on every invocation.
  - For **LangSmith**, rely on `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_PROJECT` environment variables; do not manually instantiate duplicate tracers unless running isolated evaluation datasets.
- **Flushing in Serverless/Container Shutdowns**: Ensure `langfuse_handler.flush()` (or `langfuse.flush()`) is awaited/called before the AgentCore entrypoint returns on short-lived invocations.

## 5. Python Code Quality & Testing Standards

- **Typing & Linting**: Strict Python 3.11+ type hints everywhere (`mypy --strict` / `pyright` compliant). Format and lint with `ruff`.
- **Dependency Pinning**: Manage dependencies via `pyproject.toml` (`uv` compatible), keeping `langchain`, `langgraph`, `langchain-aws`, `langgraph-checkpoint-aws`, `bedrock-agentcore`, and `langfuse` explicitly version-constrained.
- **Testability**:
  - Unit test every sub-agent graph independently using `MemorySaver()` and mocked chat models (`GenericFakeChatModel`) without requiring AWS credentials.
  - Include deterministic trajectory/eval tests asserting expected tool-call sequences and state transitions.
