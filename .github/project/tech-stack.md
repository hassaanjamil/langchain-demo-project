# Project Technology Stack & Dependencies

## 1. Runtime & Tooling Standards

- **Python Version:** `>=3.11,<3.14` (Python 3.10 is dropped by modern `langchain-core` v1.8+ packages).
- **Package & Project Manager:** `uv` (preferred) with `pyproject.toml` and `uv.lock`.
- **Deployment CLI:** Official AWS AgentCore CLI (`npm install -g @aws/agentcore`) for packaging and deploying to Bedrock AgentCore Runtime (do not use the deprecated `bedrock-agentcore-starter-toolkit` CLI).

## 2. Core Dependencies (`pyproject.toml`)

```toml
[project]
name = "modular-multi-agent-system"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    # --- Agent Orchestration & Core ---
    "langgraph>=1.2.0",              # Stateful multi-agent graph runtime, subgraphs, interrupts
    "langgraph-checkpoint>=4.3.0",   # Base checkpointing interfaces
    "langgraph-prebuilt>=1.1.0",     # Prebuilt graph nodes & tool helpers
    "langchain>=1.5.0",              # Agent harness, middleware, and create_agent
    "langchain-core>=1.8.0",         # Base runnables, messages, tools, Decisions API
    "langchain-aws>=0.2.18",         # Amazon Bedrock LLM & embeddings integrations
    "langchain-mcp-adapters>=0.1.0", # MCP tool integration for modular agents

    # --- AWS Infrastructure & AgentCore ---
    "bedrock-agentcore>=1.25.0",     # Official AgentCore Python SDK (Runtime, Memory, Gateway, Identity)
    "boto3>=1.35.0",                 # AWS SDK for Bedrock and supporting AWS services

    # --- Observability, Tracing & Evals ---
    "langsmith>=0.14.0",             # LangChain-native tracing, datasets, and evals
    "langfuse>=4.0.0",               # Open-source LLM observability, prompt registry & scoring

    # --- Validation & Configuration ---
    "pydantic>=2.9.0",               # Structured outputs, state schemas, and tool inputs
    "pydantic-settings>=2.5.0",      # Environment variable management
]

[dependency-groups]
dev = [
    "langgraph-cli>=0.4.40",         # Local graph debugging and LangGraph Studio server
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "ruff>=0.7.0",
]
```

## 3. Architectural & Coding Directives for the Agent

### Multi-Agent Orchestration (`langgraph` & `langchain`)

- **Graph Construction:** Use `StateGraph` from `langgraph.graph` for supervisor, router, or hierarchical multi-agent topologies. Isolate each specialized sub-agent as its own compiled subgraph with typed `TypedDict` or `Pydantic` state schemas.
- **Agent Creation:** Use `langchain.agents.create_agent` for standard tool-calling worker nodes. **Do not use** `langgraph.prebuilt.create_react_agent` (deprecated since v1.0).
- **Tool Modularity:** Expose shared external tools via Model Context Protocol (MCP) using `langchain-mcp-adapters` or AgentCore Gateway.

### AWS Bedrock AgentCore Integration (`bedrock-agentcore`)

- **Runtime Entrypoint:** Wrap the top-level multi-agent graph entrypoint using `BedrockAgentCoreApp` (`from bedrock_agentcore import BedrockAgentCoreApp`) and `@app.entrypoint` for session-isolated serverless execution.
- **Memory & Persistence:** Use `bedrock_agentcore.memory.MemoryClient` for cross-session long-term memory and short-term session events, paired with LangGraph checkpointers (`langgraph-checkpoint`) for graph state durability.
- **Sandboxed Tools:** Offload code execution or web browsing to `bedrock_agentcore.tools.code_interpreter_client` rather than running local subprocesses.

### Dual Observability (`langsmith` & `langfuse`)

- **LangSmith:** Configure via environment variables (`LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`) for zero-code automatic tracing of all LangChain/LangGraph runs.
- **Langfuse:** Initialize `CallbackHandler` (`from langfuse.langchain import CallbackHandler`) and inject it via `config={"callbacks": [langfuse_handler]}` at the root graph invocation so subgraphs inherit the parent trace. Use `langfuse.propagate_attributes` to attach `session_id`, `user_id`, and agent `tags`.

## 4. Required Environment Variables (`.env.example`)

```env
# AWS & Bedrock
AWS_REGION=us-east-1

# LangSmith
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_pt_...
LANGSMITH_PROJECT=modular-multi-agent

# Langfuse
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com
```
