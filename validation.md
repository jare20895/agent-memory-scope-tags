# Validation

## Automated Checks

- Command: `uv run --with pytest pytest -q`
  - Output: `8 passed in 0.35s`
  - Why it matters: Confirms the normalization rules, derived flags, CLI behavior, and invalid-input handling all work as expected.

- Command: `uv run --with ruff ruff check .`
  - Output: `All checks passed!`
  - Why it matters: Confirms the shipped Python implementation passes lint checks locally.

## Markdown Fixture Reproduction

- Command: `uv run python -m agent_memory_scope_tags.cli examples/sample-memories.yaml --output examples/generated-report.md && diff -u examples/expected-report.md examples/generated-report.md`
  - Input: `examples/sample-memories.yaml`
  - Output: `diff` produced no output
  - Why it matters: Confirms the human-readable memory tag pack is deterministic and matches the checked-in expected artifact exactly.

## JSON Fixture Reproduction

- Command: `uv run python -m agent_memory_scope_tags.cli examples/sample-memories.yaml --format json --output examples/generated-report.json && diff -u examples/expected-report.json examples/generated-report.json`
  - Input: `examples/sample-memories.yaml`
  - Output: `diff` produced no output
  - Why it matters: Confirms the machine-readable output is deterministic and matches the expected artifact exactly.

## Invalid Input Behavior

- Command: `uv run python -m agent_memory_scope_tags.cli examples/invalid-memory.yaml`
  - Input: `examples/invalid-memory.yaml`
  - Output: `error: memories[0].scope must be one of: task, session, project, org.`
  - Why it matters: Confirms the CLI rejects unsupported scope values with a specific error instead of silently accepting ambiguous memory tags.
