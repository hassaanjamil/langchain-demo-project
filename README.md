# lh-be-ai

Backend AI agents for the LH platform. The project builds a modular, multi-agent system with LangGraph, deployed to AWS Bedrock AgentCore and traced with Langfuse.

> **Status:** Early scaffold. The package layout and placeholder modules are in place. Agent logic, graphs, and the AgentCore entrypoint are not implemented yet.

## Technology Stack

| Area                | Technology                                                                                                     |
| ------------------- | -------------------------------------------------------------------------------------------------------------- |
| Language            | Python `>=3.12,<3.14` (see [.python-version](.python-version))                                                 |
| Package manager     | [uv](https://docs.astral.sh/uv/) with `pyproject.toml` and `uv.lock`                                           |
| Agent orchestration | LangGraph `>=1.2.22`, LangChain `>=1.5.1`, langchain-openai `>=1.8.2`                                          |
| Deployment          | AWS Bedrock AgentCore (`bedrock-agentcore`), AgentCore CLI (`@aws/agentcore`)                                  |
| State persistence   | `langgraph-checkpoint-postgres`, `psycopg[binary]`, `psycopg-pool`                                             |
| Observability       | Langfuse (`langfuse`), OpenTelemetry via `aws-opentelemetry-distro`, `opentelemetry-instrumentation-langchain` |

Dependencies are declared in [pyproject.toml](pyproject.toml).

## Project Architecture

The system follows a supervisor and worker-subgraph pattern:

- **LangGraph** owns orchestration: state schemas, supervisor routing, worker subgraphs, tools, and prompts.
- **AgentCore** is a thin runtime wrapper (`BedrockAgentCoreApp`) and provides managed persistence and gateway services. Business logic does not belong in the entrypoint.
- Each compiled graph must run locally with `langgraph dev` and in production with `agentcore deploy`, without code changes.

```text
AgentCore entrypoint (app/main.py)
        │
        ▼
Root supervisor graph (src/graph.py)
        │
        ├── researcher subgraph (agents/researcher/)
        └── executor subgraph   (agents/executor/)
```

The full specification is in [project-structure.md](.github/project/project-structure.md).

## Getting Started

### Prerequisites

- Python 3.12 or 3.13
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Node.js and the AgentCore CLI, for deployment: `npm install -g @aws/agentcore`
- AWS credentials with Bedrock access

### Installation

```bash
uv sync
cp .env.template .env   # then fill in your keys
```

### Configuration

Copy [.env.template](.env.template) to `.env` and set:

- `OPENROUTER_MODEL`, `OPENROUTER_BASE_URL`, and `OPENROUTER_API_KEY` for the OpenRouter model used by the approval agent
- `CLAUDE_API_KEY`, `CLAUDE_HAIKU_MODEL_ID` (for example `claude-haiku-5-5`), and `ANTHROPIC_API_URL` (for example `https://api.anthropic.com`) for the Claude Haiku model
- `AWS_REGION`, and `USE_AGENTCORE_MEMORY` to switch between AgentCore and local memory
- `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_BASE_URL` for Langfuse tracing (tracing is off when the keys are unset)

Never commit `.env`. The [.gitignore](.gitignore) excludes `.env*` except `.env.template`.

### Run the approval agent

[src/agents/approval/agent.py](src/agents/approval/agent.py) is a single LangChain agent that calls an OpenRouter model and has one tool, `get_current_utc_time`. From the repository root:

```bash
uv run --env-file .env.dev python -m agents.approval.agent "What is the current UTC time?"
```

Omit the question to use the default prompt. `uv sync` installs the modules under `src/` in editable mode and `pyproject.toml` sets `src` as the source root, so modules such as `agents` and `llm` are importable without setting `PYTHONPATH`.

## Project Structure

```text
.
├── app/                    # AgentCore runtime entrypoint (thin wrapper)
├── agentcore/              # AgentCore CLI-managed configuration
├── docs/
│   └── data/               # Sample users, happenings, approval settings, GDPR references, scan guides (see docs/data/README.md)
├── src/
│   ├── agents/             # One folder per agent: supervisor, researcher, executor, approval
│   ├── tools/              # Local tools and MCP client loader
│   ├── evals/              # Offline evaluation runner
│   ├── config.py           # Pydantic Settings
│   ├── llm.py              # Chat model factory
│   ├── memory.py           # Checkpointer and store factory
│   ├── observability.py    # Langfuse callback setup
│   ├── graph.py            # Root supervisor graph
│   └── state.py            # Global state schema
├── tests/
│   ├── unit/               # Offline, deterministic tests
│   └── integration/        # Tests that call live services
├── ARCHITECTURE.md         # Pointer to the architecture specification
├── .editorconfig           # Editor indentation rules (2 spaces; 4 for Python)
├── .githooks/              # Git hooks; pre-push runs Ruff checks (enable with `git config core.hooksPath .githooks`)
├── .prettierrc.json        # Prettier settings for Markdown, JSON, and YAML
├── .prettierignore         # Paths Prettier skips (vendored skills, lock files)
├── main.py
└── pyproject.toml
```

## Key Features

- Supervisor-based routing across specialized worker agents.
- Each agent is an isolated subgraph with its own state, nodes, and prompts.
- Shared tools exposed over MCP through `langchain-mcp-adapters` or AgentCore Gateway.
- Prompts stored in `prompts.md` files, not hardcoded in Python.
- Observability with Langfuse.
- Local development with LangGraph Studio (`langgraph dev`).

## Development Workflow

- Branch from `develop` and open pull requests back into `develop`.
- Commit messages follow the `type(scope): summary` pattern used in the existing history, for example `feat(config): ...` and `docs(context): ...`.
- Keep `uv.lock` committed and in sync with `pyproject.toml`.
- Enable the pre-push hook once per clone with `git config core.hooksPath .githooks`. Before each push it runs `uv run ruff format --check .` and `uv run ruff check .` and blocks the push on failure. Its output is also saved to `.githooks/pre-push.log` (overwritten on each push and git-ignored). Fix with `uv run ruff format .` and `uv run ruff check --fix .`, then commit.
- Put graph topology changes, prompt changes, and infrastructure changes in separate changes.

## Coding Standards

- Python code follows [PEP 8](https://peps.python.org/pep-0008/) and docstrings follow [PEP 257](https://peps.python.org/pep-0257/).
- Document all modules, classes, and functions. Comment only where logic or design decisions need explaining.
- Do not hardcode secrets, API keys, or multi-line prompts in Python files.
- Format and lint Python with Ruff: `uv run ruff format .` and `uv run ruff check .`. Python uses 4-space indentation.
- Format Markdown, JSON, and YAML with Prettier, pinned for consistent output: `npx --yes prettier@3.10.1 --write .`. Indentation is 2 spaces (see `.prettierrc.json` and `.editorconfig`).
- Add dependencies only after they are vetted for security and compatibility.
- Full rules: [project-rules.md](.github/project/project-rules.md), [coding-standards.md](.github/project/coding-standards.md).

## Testing

Tests are split into three tiers under `tests/`:

| Tier        | Location             | Scope                                                                 |
| ----------- | -------------------- | --------------------------------------------------------------------- |
| Unit        | `tests/unit/`        | Offline and deterministic. Uses fake chat models and `InMemorySaver`. |
| Integration | `tests/integration/` | Live model, AgentCore HTTP, and observability checks.                 |
| End-to-end  | `tests/e2e/`         | Multi-turn trajectories and evaluations.                              |

The testing standard requires at least 70% coverage and unit tests for every new node, edge, tool, and AgentCore wrapper:

```bash
uv run pytest -m unit --cov=src --cov-fail-under=70
```

> `pytest` and `pytest-cov` are not yet listed in `pyproject.toml`, so this command needs them added first. See [testing-standards.md](.github/project/testing-standards.md).

## Contributing

1. Create a feature branch from `develop`.
2. Follow the [coding standards](.github/project/coding-standards.md) and [project rules](.github/project/project-rules.md).
3. Add unit tests for any new node, tool, or edge.
4. Make sure the unit tests pass before opening a pull request.

## License

No license has been specified for this project yet.
