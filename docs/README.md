# Documentation

This directory contains approval-agent configuration and sample data, scanning and GDPR reference material, project guidance, and harness documentation.

## Directory contents

| Directory                                  | Contents                                                                                                                                                                                                                                              |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`configs/`](configs/)                     | [`company.json`](configs/company.json) describes the organisation; [`approval_agent.json`](configs/approval_agent.json) configures the approval agent.                                                                                                |
| [`gdpr_references/`](gdpr_references/)     | [`gdpr_image_type_references.md`](gdpr_references/gdpr_image_type_references.md) covers image classification and redaction; [`gdpr_text_type_references.md`](gdpr_references/gdpr_text_type_references.md) covers text PII and special-category data. |
| [`harness/`](harness/)                     | [`APPROVAL.md`](harness/APPROVAL.md) describes approval-agent goals, requirements, and planning context.                                                                                                                                              |
| [`project_context/`](project_context/)     | Project overview, architecture, technology, coding, security, testing, observability, deployment, release, and project rules for contributors and coding agents. See the document index below.                                                        |
| [`sampledata/`](sampledata/)               | [`users.json`](sampledata/users.json) and [`happenings.json`](sampledata/happenings.json) provide sample records; [`summary.md`](sampledata/summary.md) describes their contents and test cases.                                                      |
| [`scan_instructions/`](scan_instructions/) | [`scan_happening_image.md`](scan_instructions/scan_happening_image.md) and [`scan_happening_text.md`](scan_instructions/scan_happening_text.md) guide image and text scanning.                                                                        |

## Project context documents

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
