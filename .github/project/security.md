# Security Architecture & Coding Standards: Modular Multi-Agent System

You are building a modular, production-grade multi-agent system in Python using **LangChain**, **LangGraph**, **LangSmith**, **Langfuse**, and **AWS Bedrock AgentCore**. You MUST enforce the following security rules across every module, agent node, tool, and configuration file you generate.

## 1. Orchestration & Graph Security (LangGraph & LangChain)

- **Strict State Typing & Scoping:** Define LangGraph states using `TypedDict` or Pydantic `BaseModel` with strict validation. Sub-agents must only receive the minimal state slice required for their task—never pass raw global state, session tokens, or internal system metadata to untrusted sub-agents.
- **Input & Output Guardrails:** Wrap entry-point supervisor nodes and exit nodes with deterministic and model-based guardrails (e.g., LangChain `PIIMiddleware`, Amazon Bedrock Guardrails, or NeMo Guardrails) to block prompt injection, jailbreaks, and toxic outputs before routing.
- **Human-in-the-Loop (HITL) Interrupts:** Any tool or sub-agent action that mutates state, writes to databases, executes financial/external transactions, or calls external webhooks MUST use LangGraph's `interrupt()` / `HumanInTheLoopMiddleware` pattern requiring explicit approval before execution.
- **Cycle & Resource Caps:** Always configure explicit `recursion_limit` values on `graph.compile()` / `.invoke()` and enforce token/step budgets per agent to prevent denial-of-wallet (DoW) infinite loops.
- **Prompt Injection Defense:** Never concatenate raw user input or retrieved RAG/tool outputs directly into system prompts. Use structured message roles (`SystemMessage`, `HumanMessage`) and treat all external tool/RAG outputs as untrusted data delimited by XML tags (e.g., `<untrusted_context>...</untrusted_context>`).

## 2. Tool & Sandbox Security

- **Least-Privilege Tool Binding:** Bind only the exact tools a specific sub-agent needs (`llm.bind_tools([...])`). Never bind all tools to a supervisor or general-purpose agent.
- **Strict Pydantic Tool Schemas:** Every `@tool` function must validate arguments with strict Pydantic schemas (enforce string lengths, regex patterns, enums, and numeric bounds) to prevent injection payloads via tool parameters.
- **Sandboxed Execution:** Never use `eval()`, `exec()`, `subprocess`, or raw shell tools on the host container. Route all dynamic code execution or web browsing exclusively through **AWS Bedrock AgentCore Code Interpreter** and **AgentCore Browser** sandboxes.
- **SSRF & Network Controls:** Validate and allowlist all URLs/domains in custom HTTP tools. Block internal/private IP ranges (`169.254.169.254`, `10.0.0.0/8`, `127.0.0.1`).

## 3. Infrastructure, Identity & Memory (AWS Bedrock AgentCore)

- **Session & Identity Propagation:** Propagate end-user OAuth/OIDC claims through **AgentCore Identity** into the LangGraph `RunnableConfig` (`configurable`). Never rely on LLM-generated user IDs for data access.
- **Policy Enforcement at the Gateway:** Route external tool calls and MCP servers through **AgentCore Gateway** backed by **AgentCore Policy (Cedar)** so authorization is enforced deterministically outside the LLM's reasoning loop.
- **Memory Isolation & Poisoning Prevention:** Namespace **AgentCore Memory** (and LangGraph `Store`/checkpointers) strictly by authenticated `tenant_id` and `user_id`. Validate and sanitize payloads before writing to long-term memory (`CreateEvent`) to prevent persistent memory poisoning.
- **Secrets Management:** Never hardcode API keys, LangSmith/Langfuse keys, or AWS credentials. Load all secrets dynamically at runtime from **AWS Secrets Manager** or IAM task roles. Ensure IMDSv2 is enforced.

## 4. Observability & PII Redaction (LangSmith & Langfuse)

- **Zero-Trust Trace Masking:** Sensitive data (PII, API keys, JWTs, credentials) MUST be redacted in-process before traces leave the application:
  - **Langfuse:** Configure `mask` / `mask_otel_spans` on `LangfuseSpanProcessor` / `CallbackHandler` to scrub PII and secrets from all OpenTelemetry and LangChain spans.
  - **LangSmith:** Configure `create_anonymizer` on the LangSmith `Client` (or set `LANGSMITH_HIDE_INPUTS`/`LANGSMITH_HIDE_OUTPUTS` for high-compliance flows) so raw secrets and PII are never persisted in trace logs.
- **Metadata Hygiene:** Never attach bearer tokens, passwords, or raw PII into trace tags, session IDs, or custom metadata dictionaries.

## 5. Python Code & Dependency Hygiene

- **Safe Serialization:** Never use `pickle` or `yaml.load()` for LangGraph checkpoints or state serialization; use JSON or MsgPack serializers (`JsonPlusSerializer`).
- **Error Handling:** Catch tool and API exceptions gracefully and return sanitized error messages to the LLM—never leak stack traces, internal file paths, SQL queries, or environment variables into agent state or user responses.
