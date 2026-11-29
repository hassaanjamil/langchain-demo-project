# Project Context Standard for GitHub Copilot

This file is the canonical index for the project-context documents in this directory. GitHub Copilot must consult and follow this index and the relevant source documents when answering project questions, proposing changes, or modifying code and documentation.

## Context documents

| Document                                                 | Scope                                                                                                                       |
| -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| [project-overview.md](project-overview.md)               | Project goals, scope, objectives, and expected outcomes.                                                                    |
| [project-structure.md](project-structure.md)             | Current repository layout and the target architecture. Distinguish implemented components from scaffolds and future design. |
| [tech-stack.md](tech-stack.md)                           | Supported runtimes, dependencies, environment variables, and technology-specific guidance.                                  |
| [project-rules.md](project-rules.md)                     | Mandatory project rules. Exceptions require explicit approval as described there.                                           |
| [coding-standards.md](coding-standards.md)               | Architecture, implementation patterns, and code-quality standards.                                                          |
| [security.md](security.md)                               | Security requirements for orchestration, tools, infrastructure, observability, and dependencies.                            |
| [testing-standards.md](testing-standards.md)             | Test organization, tiers, isolation, and validation expectations.                                                           |
| [observability-standards.md](observability-standards.md) | Telemetry, tracing, callback, and observability practices.                                                                  |
| [deployment-standards.md](deployment-standards.md)       | Runtime, infrastructure, persistence, deployment, and CI/CD guidance.                                                       |
| [release-standards.md](release-standards.md)             | Versioning, release, rollback, prompt, and deployment practices.                                                            |

## Required use

- Treat this context index and the applicable project-context documents as required standards, not optional suggestions.
- Read the current structure and relevant standards before making project changes; use the narrowest applicable guidance for each task.
- Follow `project-rules.md` and the security requirements without exception unless the project maintainers explicitly approve a deviation.
- When documents describe target architecture, do not claim that a component exists unless it is present in the current repository.
- If instructions appear to conflict, preserve security and project rules, identify the conflict, and ask for maintainer clarification rather than silently disregarding a requirement.
