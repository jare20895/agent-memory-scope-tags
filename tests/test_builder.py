from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from agent_memory_scope_tags.builder import (
    MemoryTagError,
    build_memory_pack,
    load_brief,
    render_markdown,
)

FIXTURES = Path(__file__).resolve().parents[1] / "examples"


def test_build_memory_pack_matches_expected_json() -> None:
    report = build_memory_pack(load_brief(FIXTURES / "sample-memories.yaml"))
    expected = json.loads((FIXTURES / "expected-report.json").read_text(encoding="utf-8"))
    assert report == expected


def test_render_markdown_matches_expected_fixture() -> None:
    report = build_memory_pack(load_brief(FIXTURES / "sample-memories.yaml"))
    expected = (FIXTURES / "expected-report.md").read_text(encoding="utf-8")
    assert render_markdown(report) == expected


def test_edge_fixture_produces_expected_flags() -> None:
    report = build_memory_pack(load_brief(FIXTURES / "edge-memories.yaml"))
    assert report["flag_summary"] == {
        "derived-org-memory": 1,
        "sensitive-long-lived": 1,
        "tool-sourced-restricted": 1,
    }


@pytest.mark.parametrize(
    "fixture_name, message",
    [
        ("invalid-memory.yaml", "memories[0].scope must be one of: task, session, project, org."),
        ("future-memory.json", "memories[0].recorded_on cannot be after captured_on."),
    ],
)
def test_invalid_inputs_raise_useful_errors(fixture_name: str, message: str) -> None:
    with pytest.raises(MemoryTagError, match=re.escape(message)):
        build_memory_pack(load_brief(FIXTURES / fixture_name))
