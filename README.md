# Langchain demo project

Backend AI agents. The project builds a modular, multi-agent system with LangGraph, deployed to AWS Bedrock AgentCore and traced with Langfuse.

> **Status:** The approval agent and its supporting modules are implemented. The supervisor/worker graph and AgentCore runtime entrypoint remain scaffolds.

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

The current implementation is centered on a single approval agent under `src/agents/approval/`, with shared model, observability, tools, and utility modules under `src/`. The root graph and `app/main.py` are placeholders; supervisor, researcher, and executor agents are not present in the current checkout.

The [project structure specification](docs/project_context/project-structure.md) documents the current layout and separately describes the target multi-agent architecture.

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
- `LANGFUSE_TRACING_ENVIRONMENT` to label traces by environment (`development`, `staging`, or `production`)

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
├── docs/project_context/           # Project context, standards, and architecture guidance
├── agentcore/                     # AgentCore CLI scaffold
├── app/main.py                    # AgentCore entrypoint scaffold
├── docs/                           # Configs, sample data, GDPR guides, harness docs, and scan instructions
├── src/
│   ├── agents/approval/          # Approval agent, prompts, config state, and Pydantic types
│   ├── evals/                     # Evaluation runner
│   ├── tools/                     # Local tools and MCP client
│   ├── utils/                     # Shared utilities, including JSON file loading
│   ├── config.py                  # Application settings
│   ├── graph.py                   # Root graph scaffold
│   ├── llm.py                     # Model construction
│   ├── memory.py                  # Persistence helpers
│   ├── observability.py           # Langfuse and tracing helpers
│   └── state.py                    # Shared state scaffold
├── tests/
│   ├── unit/                      # Approval agent and chat tests
│   └── integration/               # Reserved for integration tests
├── ARCHITECTURE.md                 # Pointer to the architecture specification
├── main.py                         # Hello-world entrypoint scaffold
├── pyproject.toml
└── uv.lock
```

## Key Features

- Approval-agent implementation with structured output.
- Shared model construction and optional Langfuse tracing.
- JSON prompts, local tools, and an MCP client loader.
- A scaffold for future LangGraph orchestration and AgentCore deployment.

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
- Full rules: [project-rules.md](docs/project_context/project-rules.md), [coding-standards.md](docs/project_context/coding-standards.md).

## Testing

The current checkout contains approval-agent unit tests under `tests/unit/`; `tests/integration/` is reserved for future integration tests. No `tests/e2e/` directory exists yet. The broader test tiers below are the project targets:

| Tier        | Location             | Scope                                                                 |
| ----------- | -------------------- | --------------------------------------------------------------------- |
| Unit        | `tests/unit/`        | Offline and deterministic. Uses fake chat models and `InMemorySaver`. |
| Integration | `tests/integration/` | Live model, AgentCore HTTP, and observability checks.                 |
| End-to-end  | `tests/e2e/`         | Planned multi-turn trajectories and evaluations.                      |

The testing standard requires at least 70% coverage and unit tests for every new node, edge, tool, and AgentCore wrapper:

```bash
uv run pytest -m unit --cov=src --cov-fail-under=70
```

> `pytest` and `pytest-cov` are not yet listed in `pyproject.toml`, so this command needs them added first. See [testing-standards.md](docs/project_context/testing-standards.md).

## Contributing

1. Create a feature branch from `develop`.
2. Follow the [coding standards](docs/project_context/coding-standards.md) and [project rules](docs/project_context/project-rules.md).
3. Add unit tests for any new node, tool, or edge.
4. Make sure the unit tests pass before opening a pull request.

## License

No license has been specified for this project yet.
