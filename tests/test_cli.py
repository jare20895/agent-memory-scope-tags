from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = PROJECT_ROOT / "examples"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "agent_memory_scope_tags.cli", *args]
    return subprocess.run(
        cmd,
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def test_cli_prints_markdown_to_stdout() -> None:
    result = run_cli("examples/sample-memories.yaml")
    assert result.returncode == 0
    assert result.stdout == (EXAMPLES / "expected-report.md").read_text(encoding="utf-8")


def test_cli_writes_json_output() -> None:
    output_path = EXAMPLES / "tmp-report.json"
    result = run_cli("examples/sample-memories.yaml", "--format", "json", "--output", str(output_path))
    assert result.returncode == 0
    actual = json.loads(output_path.read_text(encoding="utf-8"))
    expected = json.loads((EXAMPLES / "expected-report.json").read_text(encoding="utf-8"))
    assert actual == expected
    output_path.unlink()


def test_cli_reports_invalid_input() -> None:
    result = run_cli("examples/invalid-memory.yaml")
    assert result.returncode == 1
    assert result.stderr.strip() == "error: memories[0].scope must be one of: task, session, project, org."
