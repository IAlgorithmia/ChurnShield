# Subagent Definitions

This is the canonical directory for reusable subagent specs.

Each `.md` file defines one specialised worker intended for isolated, parallel,
or long-running tasks that benefit from a dedicated context window.

## Structure Standard

```text
.agents/
  README.md
  <agent-name>.md
```

Naming:
- use kebab-case file names
- one file per role
- keep responsibilities explicit and bounded

## Platform Invocation Guide

| Platform | How to invoke |
|---|---|
| **Claude Code** | Use the `Task` tool with the agent spec as the system prompt |
| **CrewAI** | Create a `Crew` with an `Agent` per spec; use spec content as `backstory` |
| **AutoGen** | Create `AssistantAgent(system_message=<spec content>)` |
| **LangChain** | Use `ChatPromptTemplate` with spec as the system prompt |
| **Cursor / Copilot** | Open a new chat; paste the full agent spec as your first message |
| **Any custom loop** | Pass spec content as the system message; include listed context files |

## Authoring Best Practices

- Define role, scope, allowed actions, and prohibited actions.
- Keep each agent focused on one job family (review, docs, security, tests).
- Reference canonical project context files only.
- Prefer read-only defaults unless write access is required.
- Avoid embedding secrets or environment-specific tokens.

## Agent Index
| File | Purpose |
|---|---|
| `code-reviewer.md` | Reviews PRs and code files for bugs, security, and convention violations |
| `test-writer.md` | Generates unit and integration tests for specified source files |
| `security-auditor.md` | Full security scan: OWASP checklist, dependency audit, secrets scan |
| `docs-writer.md` | Generates and updates technical documentation from source code |
