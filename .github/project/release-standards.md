# Release Management & Versioning Guidelines (Multi-Agent Stack)

**Target Stack:** Python (`uv`), LangChain, LangGraph, LangSmith, Langfuse, AWS Bedrock AgentCore  
**Architecture:** Modular Multi-Agent System

---

## 1. Core Principle: Decoupled Layer Versioning

Never couple prompt iterations, graph topology changes, and infrastructure deployments into a single monolithic release cycle. Version each architectural layer independently using its native control plane:

| Layer                         | System of Record       | Versioning Mechanism                               | Promotion / Rollback Strategy                                |
| :---------------------------- | :--------------------- | :------------------------------------------------- | :----------------------------------------------------------- |
| **Application & Graph Code**  | Git + `pyproject.toml` | SemVer (`vMAJOR.MINOR.PATCH`) + Git SHA            | Git tags, CI/CD container builds (`arm64`)                   |
| **Graph State & Checkpoints** | LangGraph Checkpointer | Schema Version Field (`state_version`)             | Additive schema migrations; never mutate live DB             |
| **Prompts & Model Configs**   | Langfuse & LangSmith   | Immutable Version IDs + Environment Labels         | Move `production` / `staging` pointers (no code deploy)      |
| **Observability & Traces**    | Langfuse & LangSmith   | `release` (Git SHA/SemVer) + `version` (Sub-agent) | Filter traces by `release` & `version` to detect regressions |
| **Agent Runtime & Hosting**   | AWS Bedrock AgentCore  | Immutable Runtime Versions (`V1`, `V2`...)         | Repoint Custom Endpoints (`dev`, `staging`, `prod`)          |

---

## 2. Python Monorepo & Modular Agent Versioning (`uv`)

- **Strict Dependency Locking:** Always commit `uv.lock`. Pin `langchain`, `langgraph`, `langfuse`, `langsmith`, and `bedrock-agentcore-starter-toolkit` to exact or narrow minor ranges to prevent breaking graph/callback behavior.
- **Modular Sub-Agent Structure:** Isolate each sub-agent into its own module/package with an explicit `__version__` constant (e.g., `agents/researcher/__init__.py` -> `__version__ = "1.2.0"`).
- **Container Tagging:** Build `linux/arm64` Docker images for AgentCore. Tag images with both the Git commit SHA and SemVer (e.g., `app:v1.4.0` and `app:a1b2c3d`). **Never deploy `:latest` to staging or production.**

---

## 3. LangGraph State & Topology Rules

- **Explicit State Versioning:** Every `TypedDict` or Pydantic `State` schema MUST include a `state_version: str` field (e.g., `"1.0"`).
- **Backward-Compatible State Evolution:** When updating a sub-agent's state schema:
  - **Minor/Patch changes:** Only add optional fields with default values so active threads in the checkpointer do not crash on resume.
  - **Breaking changes:** Increment `MAJOR` version, introduce a state migration adapter node, or route new sessions to a new AgentCore endpoint while draining old threads.
- **No Hardcoded Prompts or Models:** Nodes in `graph.py` must fetch prompts and LLM hyperparameters (`model`, `temperature`) dynamically at runtime rather than hardcoding strings in Python.

---

## 4. Prompt & Configuration Management (Langfuse + LangSmith)

- **Environment Labels Over Version Numbers:**
  - **Langfuse:** Fetch prompts using environment labels (`label="production"` or `label="staging"`), never hardcoded version integers in production code.
  - **LangSmith:** If pulling from LangSmith Hub, bind deployments to environment tags (`staging`, `production`) or pin explicit commit hashes for deterministic releases.
- **Fallback Safety:** Always implement a local cached fallback (or SDK client-side caching) when fetching prompts so transient network issues to Langfuse/LangSmith do not fail AgentCore invocations.
- **Prompt-Code Sync:** When a code PR requires a new prompt variable (e.g., `{{user_context}}`), create the new prompt version in `staging` first, merge the code, verify in staging, and promote the prompt label to `production` immediately before or alongside the AgentCore endpoint cutover.

---

## 5. Observability & Trace Tagging (Langfuse & LangSmith)

The coding agent must instrument all entry points and sub-agent nodes with version metadata so regressions can be isolated to a specific release or sub-agent:

- **Global Release Tagging:**
  - Inject `LANGFUSE_RELEASE=<git_sha_or_semver>` and `LANGSMITH_REVISION_ID=<git_sha_or_semver>` via environment variables in the AgentCore runtime configuration.
- **Sub-Agent Observation Versioning (Langfuse):**
  - Wrap individual sub-agent invocations using `propagate_attributes(version="<sub_agent_semver>")` so Langfuse analytics can compare latency, token cost, and eval scores across sub-agent versions.
- **AgentCore OTEL Compatibility:**
  - When using Langfuse OpenTelemetry instrumentation inside AWS Bedrock AgentCore, set `DISABLE_ADOT_OBSERVABILITY=true` in the runtime environment to prevent telemetry collector conflicts.

---

## 6. AWS Bedrock AgentCore Deployment & Rollback Protocol

AWS Bedrock AgentCore automatically creates an immutable, numbered version (`V1`, `V2`, ...) every time `update_agent_runtime` is called.

- **Never Route Production Traffic to `DEFAULT`:** The `DEFAULT` endpoint automatically points to the latest uploaded version. Always maintain explicit custom endpoints: `dev`, `staging`, and `prod`.
- **Standard Promotion Workflow:**
  1. Build and push the `arm64` container image tagged with `<git-sha>` to Amazon ECR.
  2. Call `update_agent_runtime` with the new ECR `containerUri` to generate a new immutable AgentCore Runtime Version (`V_new`).
  3. Update the `staging` custom endpoint (`update_agent_runtime_endpoint`) to point to `V_new` and wait for state `READY`.
  4. Run automated LangSmith/Langfuse evaluation suites against the `staging` endpoint.
  5. Promote to production by updating the `prod` custom endpoint to point to `V_new`.
- **Zero-Build Rollback:** If error rates spike or eval scores drop in `prod`, immediately call `update_agent_runtime_endpoint` to repoint `prod` back to `V_previous`. Do not wait for a container rebuild.

---

## 7. Checklist for Coding Agent Before Generating a Release PR

- [ ] Bumped SemVer in `pyproject.toml` and modified sub-agent `__version__` constants.
- [ ] Updated `uv.lock` if any dependencies changed.
- [ ] Verified LangGraph `State` changes are additive or include a `state_version` migration path.
- [ ] Ensured all prompts are fetched via environment labels (`ENVIRONMENT` env var) with fallback handling.
- [ ] Verified `LANGFUSE_RELEASE` and sub-agent `propagate_attributes(version=...)` are wired up.
- [ ] Confirmed deployment scripts target immutable ECR image tags and custom AgentCore endpoints (`staging`/`prod`) rather than `:latest` or `DEFAULT`.
