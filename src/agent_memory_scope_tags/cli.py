from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .builder import MemoryTagError, build_memory_pack, load_brief, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-memory-scope-tags",
        description="Normalize local agent memory tagging records.",
    )
    parser.add_argument("input_path", help="Path to the YAML or JSON memory brief.")
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format. Defaults to markdown.",
    )
    parser.add_argument("--output", help="Optional path to write the result.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        report = build_memory_pack(load_brief(args.input_path))
    except MemoryTagError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    rendered = (
        json.dumps(report, indent=2) + "\n" if args.format == "json" else render_markdown(report)
    )
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
