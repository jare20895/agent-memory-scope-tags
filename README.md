# agent-memory-scope-tags

`agent-memory-scope-tags` is a local Python CLI that validates structured memory records and normalizes them into a deterministic tagging artifact for agent workflows.

Each memory is labeled by:

- scope
- lifespan
- sensitivity
- source

The tool emits either Markdown for human review or JSON for downstream tooling.

## Safe Public Boundary

This project is intentionally limited to local tagging conventions. It does not implement a memory store, access controls, identity-aware authorization, vector retrieval, or live policy enforcement. The user supplies the records to classify.

## Input Shape

Required top-level fields:

- `agent_name`
- `captured_on`
- `memories`

Each memory must include:

- `content`
- `scope`: `task`, `session`, `project`, or `org`
- `lifespan`: `ephemeral`, `run`, `session`, or `durable`
- `sensitivity`: `public`, `internal`, `confidential`, or `restricted`
- `source.kind`: `user`, `tool`, `system`, or `derived`
- `source.reference`
- `recorded_on`

Optional fields:

- `memory_id`
- `justification`
- `tags`

## CLI

Markdown output:

```bash
uv run python -m agent_memory_scope_tags.cli \
  examples/sample-memories.yaml \
  --output examples/generated-report.md
```

JSON output:

```bash
uv run python -m agent_memory_scope_tags.cli \
  examples/sample-memories.yaml \
  --format json \
  --output examples/generated-report.json
```

## What The Tool Produces

- Deterministic memory IDs
- Sharing rules derived from sensitivity
- Retention rules derived from lifespan
- Risk flags for sensitive long-lived memory and risky source/scope combinations
- Human-readable Markdown and machine-readable JSON outputs

## Development

```bash
uv run --with pytest pytest -q
uv run --with ruff ruff check .
```

## Non-Goals

- No backing memory database
- No live access control enforcement
- No retrieval engine or embedding system
- No hosted service or external account integrations
