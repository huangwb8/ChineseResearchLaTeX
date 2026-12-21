#!/usr/bin/env python3
"""比较改写前后的情态、因果和证据强度词，报告疑似漂移。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml


def load_pairs(config_path: Path) -> tuple[list[tuple[str, str]], list[tuple[str, str]], bool]:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    rules = config.get("modality_check", {})
    strengthening = [tuple(map(str.lower, pair)) for pair in rules.get("strengthening_pairs", [])]
    weakening = [tuple(map(str.lower, pair)) for pair in rules.get("weakening_pairs", [])]
    return strengthening, weakening, bool(rules.get("require_human_review_on_drift", True))


def occurrences(text: str, phrase: str) -> list[int]:
    pattern = re.compile(rf"\b{re.escape(phrase)}\b", re.I)
    return [index for index, line in enumerate(text.splitlines(), start=1) if pattern.search(line)]


def compare(before: str, after: str, strengthening: list[tuple[str, str]], weakening: list[tuple[str, str]], require_review: bool) -> dict:
    findings: list[dict] = []
    for kind, pairs in (("strengthening", strengthening), ("weakening", weakening)):
        for old, new in pairs:
            old_lines = occurrences(before, old)
            new_lines = occurrences(after, new)
            if not old_lines or not new_lines:
                continue
            findings.append(
                {
                    "kind": kind,
                    "before": old,
                    "after": new,
                    "before_lines": old_lines,
                    "after_lines": new_lines,
                    "status": "review" if require_review else "notice",
                }
            )
    return {
        "status": "block" if findings and require_review else "pass",
        "drift_count": len(findings),
        "human_review_required": bool(findings and require_review),
        "findings": findings,
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Modality drift check",
        "",
        f"- status: `{result['status']}`",
        f"- drift_count: `{result['drift_count']}`",
        f"- human_review_required: `{str(result['human_review_required']).lower()}`",
        "",
        "| kind | before | after | before lines | after lines | status |",
        "|---|---|---|---|---|---|",
    ]
    for item in result["findings"]:
        lines.append(
            f"| {item['kind']} | {item['before']} | {item['after']} | "
            f"{', '.join(map(str, item['before_lines']))} | {', '.join(map(str, item['after_lines']))} | {item['status']} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--config", type=Path, default=Path(__file__).resolve().parents[1] / "config.yaml")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        before = Path(args.before).expanduser().resolve().read_text(encoding="utf-8")
        after = Path(args.after).expanduser().resolve().read_text(encoding="utf-8")
        strengthening, weakening, require_review = load_pairs(args.config.expanduser().resolve())
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"modality check failed: {exc}", file=sys.stderr)
        return 2
    result = compare(before, after, strengthening, weakening, require_review)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n" if args.format == "json" else render_markdown(result)
    if args.output:
        output = args.output.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 1 if result["status"] == "block" else 0


if __name__ == "__main__":
    raise SystemExit(main())
