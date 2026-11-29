# Documentation

This directory contains approval-agent configuration and sample data, scanning and GDPR reference material, project guidance, and harness documentation.

## Directory contents

| Directory                              | Contents                                                                                                                                                                                            |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`configs/`](configs/)                 | [`company.json`](configs/company.json) describes the organisation; [`approval_agent.json`](configs/approval_agent.json) configures the approval agent.                                              |
| [`policies/`](policies/)               | [`gdpr_image_policy.md`](policies/gdpr_image_policy.md) covers image classification and redaction; [`gdpr_text_policy.md`](policies/gdpr_text_policy.md) covers text PII and special-category data. |
| [`harness/`](harness/)                 | [`APPROVAL.md`](harness/APPROVAL.md) describes approval-agent goals, requirements, and planning context.                                                                                            |
| [`project_context/`](project_context/) | Project overview, architecture, technology, coding, security, testing, observability, deployment, release, and project rules for contributors and coding agents. See the document index below.      |
| [`data/`](data/)                       | [`users.json`](data/users.json) and [`happenings.json`](data/happenings.json) provide sample records; [`summary.md`](data/summary.md) describes their contents and test cases.                      |
| [`instructions/`](instructions/)       | [`image.md`](instructions/image.md) and [`text.md`](instructions/text.md) guide image and text scanning.                                                                                            |

## Project context documents

- [`CONTEXT.md`](project_context/CONTEXT.md): mandatory index and usage standard for the project-context documents.
- [`project-overview.md`](project_context/project-overview.md): project goals, scope, and expected outcomes.
- [`project-structure.md`](project_context/project-structure.md): current repository structure and target architecture.
- [`tech-stack.md`](project_context/tech-stack.md): technologies, dependencies, and environment configuration.
- [`coding-standards.md`](project_context/coding-standards.md): architecture, implementation, and code-quality conventions.
- [`project-rules.md`](project_context/project-rules.md): non-negotiable project guidelines.
- [`security.md`](project_context/security.md): security practices for agents, tools, infrastructure, and dependencies.
- [`testing-standards.md`](project_context/testing-standards.md): test tiers, organization, and quality requirements.
- [`observability-standards.md`](project_context/observability-standards.md): telemetry, tracing, and observability guidance.
- [`deployment-standards.md`](project_context/deployment-standards.md): AgentCore deployment, persistence, and infrastructure guidance.
- [`release-standards.md`](project_context/release-standards.md): versioning, release, and rollback practices.
