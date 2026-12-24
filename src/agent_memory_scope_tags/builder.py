from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import yaml

SCOPES = ("task", "session", "project", "org")
LIFESPANS = ("ephemeral", "run", "session", "durable")
SENSITIVITIES = ("public", "internal", "confidential", "restricted")
SOURCE_KINDS = ("user", "tool", "system", "derived")

SHARING_RULES = {
    "public": "shareable",
    "internal": "team-only",
    "confidential": "review-before-sharing",
    "restricted": "do-not-share",
}

RETENTION_RULES = {
    "ephemeral": "drop-immediately",
    "run": "drop-after-run",
    "session": "drop-after-session",
    "durable": "persist-with-review",
}


class MemoryTagError(ValueError):
    """Raised when an input brief is invalid."""


def load_brief(path: str | Path) -> dict[str, Any]:
    file_path = Path(path)
    try:
        raw_text = file_path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise MemoryTagError(f"Input file not found: {file_path}") from exc

    try:
        if file_path.suffix.lower() == ".json":
            data = json.loads(raw_text)
        else:
            data = yaml.safe_load(raw_text)
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        raise MemoryTagError(f"Failed to parse input file: {exc}") from exc

    if not isinstance(data, dict):
        raise MemoryTagError("Input must be a JSON or YAML object.")
    return data


def build_memory_pack(data: dict[str, Any]) -> dict[str, Any]:
    agent_name = _require_non_empty_string(data, "agent_name")
    captured_on = _coerce_date(data.get("captured_on"), "captured_on")
    memories = data.get("memories")
    if not isinstance(memories, list) or not memories:
        raise MemoryTagError("Input must include a non-empty 'memories' list.")

    normalized_memories: list[dict[str, Any]] = []
    flag_summary: dict[str, int] = {}

    for index, memory in enumerate(memories, start=1):
        if not isinstance(memory, dict):
            raise MemoryTagError(f"memories[{index - 1}] must be an object.")

        content = _require_non_empty_string(memory, "content", prefix=f"memories[{index - 1}]")
        scope = _require_enum(memory, "scope", SCOPES, prefix=f"memories[{index - 1}]")
        lifespan = _require_enum(memory, "lifespan", LIFESPANS, prefix=f"memories[{index - 1}]")
        sensitivity = _require_enum(
            memory, "sensitivity", SENSITIVITIES, prefix=f"memories[{index - 1}]"
        )
        source = memory.get("source")
        if not isinstance(source, dict):
            raise MemoryTagError(f"memories[{index - 1}].source must be an object.")
        source_kind = _require_enum(
            source, "kind", SOURCE_KINDS, prefix=f"memories[{index - 1}].source"
        )
        source_reference = _require_non_empty_string(
            source, "reference", prefix=f"memories[{index - 1}].source"
        )
        recorded_on = _coerce_date(memory.get("recorded_on"), f"memories[{index - 1}].recorded_on")
        if recorded_on > captured_on:
            raise MemoryTagError(f"memories[{index - 1}].recorded_on cannot be after captured_on.")

        memory_id = _optional_string(memory.get("memory_id"), "memory_id") or f"MEM-{index:03d}"
        justification = _optional_string(memory.get("justification"), "justification")
        tags = memory.get("tags", [])
        if tags is None:
            tags = []
        if not isinstance(tags, list) or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            raise MemoryTagError(f"memories[{index - 1}].tags must be a list of non-empty strings.")
        tags = [tag.strip() for tag in tags]

        flags: list[str] = []
        if sensitivity in {"confidential", "restricted"} and lifespan == "durable":
            flags.append("sensitive-long-lived")
        if scope == "org" and source_kind == "derived":
            flags.append("derived-org-memory")
        if sensitivity == "restricted" and source_kind == "tool":
            flags.append("tool-sourced-restricted")

        for flag in flags:
            flag_summary[flag] = flag_summary.get(flag, 0) + 1

        normalized_memories.append(
            {
                "memory_id": memory_id,
                "content": content,
                "scope": scope,
                "lifespan": lifespan,
                "sensitivity": sensitivity,
                "sharing_rule": SHARING_RULES[sensitivity],
                "retention_rule": RETENTION_RULES[lifespan],
                "source": {"kind": source_kind, "reference": source_reference},
                "recorded_on": recorded_on.isoformat(),
                "age_days": (captured_on - recorded_on).days,
                "justification": justification,
                "tags": tags,
                "flags": flags,
            }
        )

    return {
        "tool": "agent-memory-scope-tags",
        "agent_name": agent_name,
        "captured_on": captured_on.isoformat(),
        "memory_count": len(normalized_memories),
        "flag_summary": dict(sorted(flag_summary.items())),
        "memories": normalized_memories,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Agent Memory Scope Tag Pack",
        "",
        f"- Agent: {report['agent_name']}",
        f"- Captured on: {report['captured_on']}",
        f"- Memories: {report['memory_count']}",
    ]
    flags = report["flag_summary"]
    lines.append(
        f"- Flags: {', '.join(f'{key}={value}' for key, value in flags.items()) if flags else 'none'}"
    )
    lines.extend(
        [
            "",
            "| Memory ID | Scope | Lifespan | Sensitivity | Flags |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for memory in report["memories"]:
        lines.append(
            f"| {memory['memory_id']} | {memory['scope']} | {memory['lifespan']} | "
            f"{memory['sensitivity']} | {', '.join(memory['flags']) if memory['flags'] else 'none'} |"
        )

    for memory in report["memories"]:
        lines.extend(
            [
                "",
                f"## {memory['memory_id']}",
                "",
                f"Content: {memory['content']}",
                "",
                f"Source: {memory['source']['kind']} ({memory['source']['reference']})",
                "",
                f"Recorded on: {memory['recorded_on']} ({memory['age_days']} days old)",
                "",
                f"Scope: {memory['scope']}",
                "",
                f"Lifespan: {memory['lifespan']} -> {memory['retention_rule']}",
                "",
                f"Sensitivity: {memory['sensitivity']} -> {memory['sharing_rule']}",
                "",
                f"Justification: {memory['justification'] or 'n/a'}",
                "",
                f"Tags: {', '.join(memory['tags']) if memory['tags'] else 'none'}",
                "",
                f"Flags: {', '.join(memory['flags']) if memory['flags'] else 'none'}",
            ]
        )
    return "\n".join(lines) + "\n"


def _require_non_empty_string(
    data: dict[str, Any], key: str, prefix: str | None = None
) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        field = f"{prefix}.{key}" if prefix else key
        raise MemoryTagError(f"{field} must be a non-empty string.")
    return value.strip()


def _optional_string(value: Any, field_name: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise MemoryTagError(f"{field_name} must be a non-empty string when provided.")
    return value.strip()


def _require_enum(
    data: dict[str, Any], key: str, choices: tuple[str, ...], prefix: str | None = None
) -> str:
    value = data.get(key)
    field = f"{prefix}.{key}" if prefix else key
    if value not in choices:
        choice_text = ", ".join(choices)
        raise MemoryTagError(f"{field} must be one of: {choice_text}.")
    return value


def _coerce_date(value: Any, field_name: str) -> date:
    if isinstance(value, date):
        return value
    if not isinstance(value, str) or not value.strip():
        raise MemoryTagError(f"{field_name} must be a non-empty string.")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise MemoryTagError(f"{field_name} must use YYYY-MM-DD format.") from exc
