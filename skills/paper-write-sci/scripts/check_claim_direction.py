#!/usr/bin/env python3
"""定位缺少任务或参照标准的比较主张。

该脚本只做确定性的定位，不替代作者或 AI 的语义判断。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml


def load_rules(config_path: Path) -> tuple[list[str], list[str], list[str], bool]:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    rules = config.get("comparison_claim_check", {})
    terms = [str(item).lower() for item in rules.get("directional_terms", [])]
    task_markers = [str(item).lower() for item in rules.get("task_markers", [])]
    baseline_markers = [str(item).lower() for item in rules.get("baseline_markers", [])]
    return terms, task_markers, baseline_markers, bool(rules.get("require_task_and_baseline", True))


def scan(text: str, terms: list[str], task_markers: list[str], baseline_markers: list[str], require_binding: bool) -> dict:
    findings: list[dict] = []
    task_pattern = re.compile("|".join(re.escape(item) for item in task_markers), re.I) if task_markers else None
    baseline_pattern = re.compile("|".join(re.escape(item) for item in baseline_markers), re.I) if baseline_markers else None
    lines = text.splitlines()
    for line_number, line in enumerate(lines, start=1):
        lowered = line.lower()
        matched = [term for term in terms if re.search(rf"\b{re.escape(term)}\b", lowered)]
        if not matched:
            continue
        context = "\n".join(lines[max(0, line_number - 2) : min(len(lines), line_number + 1)])
        has_task = bool(task_pattern and task_pattern.search(context))
        has_baseline = bool(baseline_pattern and baseline_pattern.search(context))
        has_binding = has_task and has_baseline
        findings.append(
            {
                "line": line_number,
                "terms": matched,
                "text": line.strip(),
                "task_marker_found": has_task,
                "baseline_marker_found": has_baseline,
                "task_or_baseline_marker_found": has_binding,
                "status": "review" if has_binding else ("block" if require_binding else "review"),
                "reason": "未在同一行同时发现任务和参照标准" if not has_binding else "发现可能的任务和参照标记，仍需语义确认",
            }
        )
    unbound = [item for item in findings if not item["task_or_baseline_marker_found"]]
    return {
        "status": "block" if unbound and require_binding else "review" if findings else "pass",
        "directional_claim_count": len(findings),
        "unbound_claim_count": len(unbound),
        "findings": findings,
        "human_review_required": bool(findings),
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Comparison claim audit",
        "",
        f"- status: `{result['status']}`",
        f"- directional_claim_count: `{result['directional_claim_count']}`",
        f"- unbound_claim_count: `{result['unbound_claim_count']}`",
        f"- human_review_required: `{str(result['human_review_required']).lower()}`",
        "",
        "| line | terms | task marker | baseline marker | status | text |",
        "|---:|---|---|---|---|---|",
    ]
    for item in result["findings"]:
        text = item["text"].replace("|", "\\|")
        lines.append(
            f"| {item['line']} | {', '.join(item['terms'])} | "
            f"{str(item['task_marker_found']).lower()} | {str(item['baseline_marker_found']).lower()} | "
            f"{item['status']} | {text} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="待审查的纯文本或 Markdown 文件")
    parser.add_argument("--config", type=Path, default=Path(__file__).resolve().parents[1] / "config.yaml")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        text = Path(args.input).expanduser().resolve().read_text(encoding="utf-8")
        terms, task_markers, baseline_markers, require_binding = load_rules(args.config.expanduser().resolve())
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"claim direction check failed: {exc}", file=sys.stderr)
        return 2
    result = scan(text, terms, task_markers, baseline_markers, require_binding)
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
