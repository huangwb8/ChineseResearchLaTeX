#!/usr/bin/env python3
"""生成 Discussion 的结果复述、思想任务和定量锚点清单。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml


STOPWORDS = {
    "the", "and", "that", "this", "with", "from", "were", "was", "are", "for", "into", "our", "their",
    "these", "those", "using", "showed", "shows", "study", "results", "based", "also", "than", "which",
}
TASK_MARKERS = {
    "thought_shift": ("perspective", "framework", "reference", "relational", "参照", "关系性", "改变了"),
    "literature_positioning": ("previous", "prior", "literature", "reported", "已有研究", "文献"),
    "clinical_or_mechanistic_meaning": ("clinical", "mechanism", "biological", "treatment", "临床", "机制", "生物学"),
    "limitation_boundary": ("limitation", "limited", "boundary", "caveat", "局限", "边界", "尚未"),
    "future_validation": ("future", "validate", "validation", "next", "后续", "验证", "需要进一步"),
}


def paragraphs(text: str) -> list[str]:
    chunks = re.split(r"\n\s*\n", text)
    return [re.sub(r"\s+", " ", chunk).strip() for chunk in chunks if chunk.strip()]


def tokens(text: str) -> set[str]:
    return {token.lower() for token in re.findall(r"[A-Za-z][A-Za-z-]{3,}", text) if token.lower() not in STOPWORDS}


def load_limit(config_path: Path) -> int:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    return int(config.get("section_role_check", {}).get("discussion", {}).get("max_quantitative_anchor_per_paragraph", 1))


def audit(results_text: str, discussion_text: str, max_anchors: int) -> dict:
    result_paragraphs = paragraphs(results_text)
    discussion_paragraphs = paragraphs(discussion_text)
    result_tokens = tokens(results_text)
    findings: list[dict] = []
    for index, paragraph in enumerate(discussion_paragraphs, start=1):
        paragraph_tokens = tokens(paragraph)
        overlap = sorted(paragraph_tokens & result_tokens)
        anchors = re.findall(r"(?:\b(?:AUC|ORR|HR|CI|p)\b\s*[=<>]?\s*\d[\d.%]*|\bFig(?:ure)?\.?\s*\w+|\bTable\s*\w+|\b\d+(?:\.\d+)?%\b)", paragraph, re.I)
        tasks = [name for name, markers in TASK_MARKERS.items() if any(marker.lower() in paragraph.lower() for marker in markers)]
        repeated = len(overlap) >= 5 and bool(anchors)
        findings.append(
            {
                "paragraph": index,
                "quantitative_anchor_count": len(anchors),
                "quantitative_anchors": anchors,
                "result_overlap_tokens": overlap[:20],
                "possible_result_repetition": repeated,
                "concept_tasks": tasks,
                "thought_task_missing": not any(task in tasks for task in ("thought_shift", "clinical_or_mechanistic_meaning", "literature_positioning")),
                "anchor_over_limit": len(anchors) > max_anchors,
                "text": paragraph,
            }
        )
    missing_thought = sum(1 for item in findings if item["thought_task_missing"])
    repeated = sum(1 for item in findings if item["possible_result_repetition"])
    return {
        "status": "block" if missing_thought == len(findings) and findings else "review" if findings else "block",
        "paragraph_count": len(findings),
        "result_paragraph_count": len(result_paragraphs),
        "repetition_candidate_count": repeated,
        "thought_task_missing_count": missing_thought,
        "human_review_required": True,
        "findings": findings,
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Discussion audit",
        "",
        f"- status: `{result['status']}`",
        f"- paragraph_count: `{result['paragraph_count']}`",
        f"- repetition_candidate_count: `{result['repetition_candidate_count']}`",
        f"- thought_task_missing_count: `{result['thought_task_missing_count']}`",
        "",
        "| paragraph | anchors | repeated? | thought task missing? | concept tasks |",
        "|---:|---:|---|---|---|",
    ]
    for item in result["findings"]:
        lines.append(
            f"| {item['paragraph']} | {item['quantitative_anchor_count']} | "
            f"{str(item['possible_result_repetition']).lower()} | {str(item['thought_task_missing']).lower()} | "
            f"{', '.join(item['concept_tasks']) or '—'} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", required=True)
    parser.add_argument("--discussion", required=True)
    parser.add_argument("--config", type=Path, default=Path(__file__).resolve().parents[1] / "config.yaml")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        results_text = Path(args.results).expanduser().resolve().read_text(encoding="utf-8")
        discussion_text = Path(args.discussion).expanduser().resolve().read_text(encoding="utf-8")
        max_anchors = load_limit(args.config.expanduser().resolve())
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"discussion audit failed: {exc}", file=sys.stderr)
        return 2
    result = audit(results_text, discussion_text, max_anchors)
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
