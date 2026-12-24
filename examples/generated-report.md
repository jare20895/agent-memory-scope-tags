# Agent Memory Scope Tag Pack

- Agent: Weekly Repo Safety Agent
- Captured on: 2026-05-24
- Memories: 2
- Flags: none

| Memory ID | Scope | Lifespan | Sensitivity | Flags |
| --- | --- | --- | --- | --- |
| MEM-001 | task | run | internal | none |
| MEM-002 | session | session | public | none |

## MEM-001

Content: The current task only needs the repo root and local project checklist path.

Source: user (user message on 2026-05-24)

Recorded on: 2026-05-24 (0 days old)

Scope: task

Lifespan: run -> drop-after-run

Sensitivity: internal -> team-only

Justification: Needed to scope file operations to the requested workspace only.

Tags: workspace, path

Flags: none

## MEM-002

Content: The strict prompt requires clearing checkout locks when the agent stops or finishes.

Source: system (StarterPrompt.md)

Recorded on: 2026-05-24 (0 days old)

Scope: session

Lifespan: session -> drop-after-session

Sensitivity: public -> shareable

Justification: Needed to prevent stale claims on the master checklist.

Tags: protocol, checklist

Flags: none
