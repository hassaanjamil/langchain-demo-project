# Observability & Telemetry Architecture Guidelines

## 1. Core Architectural Principle: OpenTelemetry (OTel) as the Single Spine

Do NOT mix proprietary SDK callbacks with manual OTel spans randomly across agent modules. Standardize all telemetry through **OpenTelemetry (OTel)** using `opentelemetry-instrumentation-langchain` (or `openinference-instrumentation-langchain`) so a single trace tree flows seamlessly across AWS Bedrock AgentCore, LangSmith, and Langfuse.

## 2. AWS Bedrock AgentCore Runtime & ADOT Rules

- **Default AWS Mode (CloudWatch / X-Ray / AgentCore Evaluations):**
  - Package `aws-opentelemetry-distro` and `opentelemetry-instrumentation-langchain>=0.55.0` in the container.
  - Launch the entrypoint via `opentelemetry-instrument python -m <entrypoint>`.
  - Ensure LangGraph states use canonical LangChain message objects (`HumanMessage`, `AIMessage`, `ToolMessage`) so AgentCore auto-discovers workflow, tool, and chat spans (`gen_ai.operation.name`, `traceloop.span.kind`).
- **External OTLP Routing Mode (Sending AgentCore traces directly to Langfuse/LangSmith):**
  - When routing AgentCore runtime telemetry to Langfuse or LangSmith instead of AWS ADOT, explicitly disable ADOT to prevent exporter collisions:
    - Set `DISABLE_ADOT_OBSERVABILITY="true"` in runtime environment variables (or `disable_otel=True` in runtime config).
    - Configure `OTEL_EXPORTER_OTLP_ENDPOINT` and `OTEL_EXPORTER_OTLP_HEADERS` for the target backend.

## 3. Dual-Sink Strategy (LangSmith + Langfuse)

When both LangSmith and Langfuse are active in the project, isolate their initialization in a single `observability/telemetry.py` factory—never inside individual agent nodes:

- **LangSmith:** Enable via environment variables (`LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `LANGSMITH_OTEL_ENABLED=true` if unifying via OTel).
- **Langfuse:** Attach `langfuse.langchain.CallbackHandler` at the top-level graph invocation (`config={"callbacks": [langfuse_handler]}`) OR ingest via Langfuse's OTLP endpoint (`/api/public/otel`).
- **Never instantiate new callback handlers inside sub-agent nodes or tools**; always inherit and propagate `RunnableConfig` down the execution tree.

## 4. Multi-Agent Modularity & Context Propagation Rules

1. **Strict `RunnableConfig` Forwarding:** Every LangGraph node, supervisor router, and sub-agent invocation MUST accept `config: RunnableConfig` and pass it into every nested `.invoke()`, `.ainvoke()`, `.stream()`, and tool call. Dropping `config` breaks parent-child span nesting and creates orphaned traces.
2. **Subgraph & Sub-Agent Isolation:**
   - Compile each modular sub-agent as its own `StateGraph` with a descriptive `name` (`graph.compile(name="research_subagent")`).
   - Pass shared trace metadata (`session_id`, `user_id`, `thread_id`, `agent_role`, `environment`) via `config["metadata"]` and `config["configurable"]` at the supervisor entrypoint.
3. **Async Context Safety:** When using `asyncio.gather()` or background tasks for parallel sub-agents, explicitly copy the OpenTelemetry `contextvars` context (`context.get_current()`) so parallel branches attach to the parent supervisor span.

## 5. Span Hygiene, Security & Payloads

- **Zero Telemetry Boilerplate in Business Logic:** Agent logic, prompts, and tool functions must remain decoupled from vendor-specific logging. Use a lightweight `@observe_node` wrapper or OTel span attributes only for domain-specific KPIs (e.g., `agent.handoff_target`, `rag.doc_count`).
- **PII & Secret Redaction:** Never log raw API keys, AWS credentials, or unredacted PII in span attributes or metadata. Mask sensitive fields before attaching them to `RunnableConfig` metadata.
- **Graceful Degradation:** Telemetry exporter failures (network timeouts to LangSmith/Langfuse) must never crash or block agent execution.
