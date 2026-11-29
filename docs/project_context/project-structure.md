# Project Architecture & Coding Agent Specification

**Stack:** Python 3.12+, `uv`, LangChain, LangGraph, AWS Bedrock AgentCore, Langfuse (OTEL)

## Current Implementation

The current checkout contains an approval agent in `src/agents/approval/`, shared model, persistence, observability, tools, and utility modules, plus unit tests for the approval agent. The root graph (`src/graph.py`), shared state (`src/state.py`), `app/main.py`, and `main.py` are scaffolds. The supervisor, researcher, and executor agents described in the target design below are not currently present.

## 1. Target Architectural Principles

1. **Strict Separation of Runtime & Orchestration:**
    - **LangGraph** owns all multi-agent orchestration, state schemas, supervisor routing, subgraphs, tools, and prompts.
    - **AWS Bedrock AgentCore** is strictly a thin deployment/runtime wrapper (`BedrockAgentCoreApp`) and managed persistence/gateway provider. Business logic MUST NOT live inside the AgentCore entrypoint.
2. **Modular Subgraph Pattern (Supervisor + Worker Subgraphs):**
    - Each specialized agent lives in its own isolated module under `src/agents/<agent_name>/` with its own `state.py`, `nodes.py`, `prompts.md`, and `graph.py` returning a compiled `StateGraph`.
    - Subgraphs communicate with the root supervisor via typed state mapping or LangGraph `Command` handoffs.
3. **Dual-Compatible Local & Cloud Execution:**
    - Every compiled graph must run locally via `langgraph dev` (LangGraph Studio) AND in production via `agentcore deploy` without code changes.
4. **Observability (Langfuse):**
    - **Langfuse** is wired through `langfuse.langchain.CallbackHandler` for LangChain/LangGraph runs, and ingests OpenTelemetry (OTEL) spans via its `/api/public/otel` endpoint using `aws-opentelemetry-distro` + `opentelemetry-instrumentation-langchain` on AgentCore (when `disable_otel=True` is set on AgentCore).

---

## 2. Current Repository Structure

The tree below reflects the current checkout. Scaffold files are marked explicitly; the target architecture in the following sections describes future development guidance.

```text
project-root/
├── docs/project_context/               # GitHub Copilot configuration and workflow files
├── agentcore/                     # AgentCore CLI scaffold (.gitkeep)
├── app/
│   └── main.py                    # AgentCore runtime scaffold
├── docs/
│   ├── project_context/           # Project context, standards, and specifications
│   ├── configs/                   # Company and approval-agent configuration
│   ├── gdpr_references/           # GDPR classification and redaction references
│   ├── harness/                   # Approval-agent harness documentation
│   ├── sampledata/                # Sample users, happenings, and summary
│   └── scan_instructions/         # Happening text and image scan guides
├── src/
│   ├── agents/approval/
│   │   ├── configs/state.py       # Approval-agent state scaffold
│   │   ├── prompts/               # system_prompt.json and user_prompt.json
│   │   ├── pydantic/types.py      # Approval-agent schemas
│   │   └── agent.py               # Approval agent entry module
│   ├── evals/run_evals.py         # Evaluation runner
│   ├── tools/                     # Local tools and MCP client
│   ├── utils/file.py              # JSON file loader
│   ├── config.py                  # Application settings scaffold
│   ├── graph.py                   # Root graph scaffold
│   ├── llm.py                     # Model construction
│   ├── memory.py                  # Persistence helpers
│   ├── observability.py           # Langfuse and tracing helpers
│   └── state.py                   # Shared state scaffold
├── tests/
│   ├── unit/                      # Approval-agent unit tests
│   └── integration/               # Reserved for integration tests
├── main.py                        # Hello-world entrypoint scaffold
├── pyproject.toml
└── uv.lock
└── tests/
    ├── unit/                      # Mocked LLM unit tests for individual nodes & tools
    └── integration/               # End-to-end subgraph & supervisor state transition tests
```

---

## 3. Target Implementation Rules for the Coding Agent

The rules below describe the intended modular LangGraph and AgentCore architecture; they do not imply that the referenced modules or workflows already exist in the current checkout.

### A. LLM & State Initialization (`src/llm.py` & `state.py`)

- Always use `langchain.chat_models.init_chat_model` with `model_provider="bedrock_converse"` so tool calling, structured output, and token metadata normalize cleanly across Bedrock models.
- Define all agent handoff decisions and final responses using **Pydantic v2 `BaseModel`** schemas with `.with_structured_output()`.
- Keep prompts in `.md` files next to the agent's `nodes.py`—never hardcode multi-line prompts inside Python files.

### B. Subgraph Modularity (`src/agents/<name>/`)

- Every worker agent MUST expose a `build_<name>_graph()` function that returns a compiled `CompiledStateGraph`.
- Worker subgraphs should accept only the subset of state they need and return structured updates back to the parent supervisor state.
- Use `langgraph.types.Command` for dynamic supervisor-to-worker routing and human-in-the-loop (`interrupt()`) breakpoints.

### C. Memory & Persistence (`src/memory.py`)

- **Production (AgentCore):** Use `langgraph-checkpoint-aws`:
    - `AgentCoreMemorySaver` for short-term thread/session checkpointing (`thread_id` = AgentCore `session_id`).
    - `AgentCoreMemoryStore` for cross-session long-term semantic memory (`actor_id` = AgentCore `actor_id`).
- **Local Dev (`langgraph dev`):** Do NOT pass a custom checkpointer when exporting the graph in `langgraph.json` (LangGraph Platform/Studio injects its own persistence automatically). Guard checkpointer injection behind an environment flag (`USE_AGENTCORE_MEMORY=true`).

### D. AWS Bedrock AgentCore Entrypoint (`app/main.py`)

Keep `app/main.py` minimal and strictly responsible for payload parsing, session/actor mapping, and streaming:

```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from graph import create_root_graph
from observability import init_observability

init_observability()
app = BedrockAgentCoreApp()
graph = create_root_graph(use_agentcore_memory=True)


@app.entrypoint
async def invoke(payload: dict, context):
    prompt = payload.get("prompt", "")
    session_id = getattr(context, "session_id", None) or payload.get(
        "session_id", "default-session"
    )
    actor_id = payload.get("actor_id", "default-actor")

    config = {
        "configurable": {
            "thread_id": session_id,
            "actor_id": actor_id,
        },
        "metadata": {
            "langfuse_session_id": session_id,
            "langfuse_user_id": actor_id,
        },
    }

    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config=config,
    )
    return {"result": result["messages"][-1].content}


if __name__ == "__main__":
    app.run()
```

### E. Observability Wiring (`src/observability.py`)

- **Langfuse (callbacks):** Activated when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set in `.env` / AgentCore runtime environment variables. Pass `langfuse_callbacks()` as `config={"callbacks": ...}` at the root invocation, and call `shutdown_langfuse()` before short-lived processes exit.
- **Langfuse (via OpenTelemetry, AgentCore):**
    - Include `aws-opentelemetry-distro` and `opentelemetry-instrumentation-langchain` in `pyproject.toml`.
    - When deploying to AgentCore with Langfuse, configure OTEL exporter variables (`OTEL_EXPORTER_OTLP_ENDPOINT="https://langfuse.com"`, `OTEL_EXPORTER_OTLP_HEADERS="Authorization=Basic <base64(pk:sk)>"`) and set `disable_otel=True` in the AgentCore runtime config if routing exclusively to Langfuse instead of CloudWatch.

### F. `langgraph.json` Configuration

Root `langgraph.json` must register both the root supervisor and individual worker subgraphs so developers can inspect and debug each sub-agent independently in LangGraph Studio:

```json
{
    "dependencies": ["."],
    "graphs": {
        "supervisor": "./src/graph.py:studio_graph",
        "researcher": "./src/agents/researcher/graph.py:studio_graph",
        "executor": "./src/agents/executor/graph.py:studio_graph"
    },
    "env": ".env"
}
```

---

## 4. Required Dependencies (`pyproject.toml`)

```toml
[project]
name = "multi-agent-system"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "langchain>=0.3.0",
    "langchain-aws>=0.2.0",
    "langgraph>=0.3.0",
    "langgraph-checkpoint-aws>=0.1.0",
    "langfuse>=5.2.0",
    "bedrock-agentcore>=0.1.0",
    "aws-opentelemetry-distro>=0.18.0",
    "opentelemetry-instrumentation-langchain>=0.55.0",
    "pydantic-settings>=2.0.0",
]
```

## 5. Step-by-Step Workflow for Adding a New Agent

When instructed to add a new specialized agent `<agent_name>`:

1. Create `src/agents/<agent_name>/` with `state.py`, `prompts.md`, `nodes.py`, and `graph.py`.
2. Export both `build_<agent_name>_graph()` (for parent graph composition) and `studio_graph` (for `langgraph.json`).
3. Register `<agent_name>` in `langgraph.json`.
