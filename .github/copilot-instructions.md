# GitHub Copilot Instructions for the Project

## Overview

This document provides instructions for configuring and using GitHub Copilot effectively within the project. It outlines the context mapping files, their purpose, and the non-negotiable guidelines that must be followed to ensure consistent and high-quality code suggestions from Copilot.

## Non-Negotiable Project Context Standard

[`docs/project_context/CONTEXT.md`](../docs/project_context/CONTEXT.md) is the canonical index and a mandatory standard for GitHub Copilot. Copilot must consult and follow it and all applicable project-context documents when answering project questions or changing project files.

## Non-Negotiable Guidelines

The requirements in [`docs/project_context/project-rules.md`](../docs/project_context/project-rules.md) are mandatory and cannot be overridden or ignored without explicit approval from the project maintainers.

## Skills

Use a skill when its documented scope matches the task. Follow its `SKILL.md` workflow and any referenced materials it requires; do not treat unrelated skills as universally applicable.

| Skill                                                                      | Use for                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [gdpr-compliant](skills/gdpr-compliant/SKILL.md)                           | Engineering or review involving personal data, privacy, retention, data rights, or GDPR compliance. Includes `references/data-rights.md` and `references/security.md`.                                                                                                                                                                                                                                                                                                                                  |
| [python-mcp-server-generator](skills/python-mcp-server-generator/SKILL.md) | Creating a Python MCP server or exposing Python functions, an API, or a database as MCP tools. Includes `references/streamable-http.md`.                                                                                                                                                                                                                                                                                                                                                                |
| [readme-blueprint-generator](skills/readme-blueprint-generator/SKILL.md)   | Generating a repository README from project documentation and repository context.                                                                                                                                                                                                                                                                                                                                                                                                                       |
| [security-review](skills/security-review/SKILL.md)                         | Explicit security reviews, audits, or vulnerability-finding requests. Follow its [language patterns](skills/security-review/references/language-patterns.md), [vulnerability categories](skills/security-review/references/vuln-categories.md), [secret patterns](skills/security-review/references/secret-patterns.md), [vulnerable package list](skills/security-review/references/vulnerable-packages.md), and [report format](skills/security-review/references/report-format.md) where applicable. |

## Agents

Agent profiles define behavior for work delegated to that agent. When using a listed agent, follow its profile and keep its work within the requested scope.

| Agent                             | Purpose                                                                                            |
| --------------------------------- | -------------------------------------------------------------------------------------------------- |
| [QA](agents/qa-subagent.agent.md) | Test planning, bug investigation, edge-case analysis, and verification of implementation behavior. |

## Instructions

Follow every instruction file whose `applyTo` pattern matches the files or task being handled. These instructions supplement the project-context standards; they do not override mandatory security or project rules.

| Instruction file                                                                            | Applies to       | Purpose                                                          |
| ------------------------------------------------------------------------------------------- | ---------------- | ---------------------------------------------------------------- |
| [Prompt file guidelines](instructions/prompt.instructions.md)                               | `**/*.prompt.md` | Requirements for authoring and maintaining Copilot prompt files. |
| [QA engineering best practices](instructions/qa-engineering-best-practices.instructions.md) | `**`             | Testing strategy, test quality, automation, and QA practices.    |
