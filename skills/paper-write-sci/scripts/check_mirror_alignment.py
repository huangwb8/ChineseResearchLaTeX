#!/usr/bin/env python3
"""检查中英文镜像的标题数量、顺序和段落边界。

本脚本不判断翻译质量，也不要求中英文标题字面相同。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


HEADING_RE = re.compile(r"^\s*(?:#{1,6}\s+(.+?)\s*$|\\(?:section|subsection|subsubsection)\{(.+?)\})")


def read_structure(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    headings: list[str] = []
    heading_levels: list[int] = []
    paragraphs: list[str] = []
    paragraph_heading_flags: list[bool] = []
    current: list[str] = []
    current_has_heading = False
    for raw in lines:
        line = re.sub(r"(?<!\\)%.*$", "", raw).strip()
        match = HEADING_RE.match(line)
        if match:
            headings.append((match.group(1) or match.group(2) or "").strip())
            heading_levels.append(len(re.match(r"^\s*(#+)", line).group(1)) if re.match(r"^\s*(#+)", line) else 1)
            current_has_heading = True
        if line:
            current.append(line)
        elif current:
            paragraphs.append(" ".join(current))
            paragraph_heading_flags.append(current_has_heading)
            current = []
            current_has_heading = False
    if current:
        paragraphs.append(" ".join(current))
        paragraph_heading_flags.append(current_has_heading)
    return {
        "path": str(path),
        "heading_count": len(headings),
        "headings": headings,
        "heading_levels": heading_levels,
        "paragraph_count": len(paragraphs),
        "paragraph_heading_flags": paragraph_heading_flags,
        "paragraph_hashes": [hashlib.sha256(item.encode("utf-8")).hexdigest()[:12] for item in paragraphs],
    }


def compare(english: dict, chinese: dict) -> dict:
    heading_count_match = english["heading_count"] == chinese["heading_count"]
    heading_order_match = english["heading_levels"] == chinese["heading_levels"]
    paragraph_count_match = english["paragraph_count"] == chinese["paragraph_count"]
    paragraph_boundary_match = english["paragraph_heading_flags"] == chinese["paragraph_heading_flags"]
    status = "pass" if heading_count_match and heading_order_match and paragraph_count_match and paragraph_boundary_match else "block"
    return {
        "status": status,
        "heading_count_match": heading_count_match,
        "heading_order_match": heading_order_match,
        "paragraph_count_match": paragraph_count_match,
        "paragraph_boundary_match": paragraph_boundary_match,
        "english": english,
        "chinese": chinese,
        "human_review_required": True,
        "note": "只比较结构，不判断翻译质量或语义等价性",
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Bilingual mirror alignment",
        "",
        f"- status: `{result['status']}`",
        f"- heading_count_match: `{str(result['heading_count_match']).lower()}`",
        f"- heading_order_match: `{str(result['heading_order_match']).lower()}`",
        f"- paragraph_count_match: `{str(result['paragraph_count_match']).lower()}`",
        f"- paragraph_boundary_match: `{str(result['paragraph_boundary_match']).lower()}`",
        f"- human_review_required: `{str(result['human_review_required']).lower()}`",
        f"- note: {result['note']}",
        "",
        "| side | heading count | paragraph count | headings |",
        "|---|---:|---:|---|",
    ]
    for side in ("english", "chinese"):
        item = result[side]
        headings = " / ".join(item["headings"]).replace("|", "\\|")
        lines.append(f"| {side} | {item['heading_count']} | {item['paragraph_count']} | {headings} |")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--english", required=True)
    parser.add_argument("--chinese", required=True)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        english = read_structure(Path(args.english).expanduser().resolve())
        chinese = read_structure(Path(args.chinese).expanduser().resolve())
    except OSError as exc:
        print(f"mirror alignment check failed: {exc}", file=sys.stderr)
        return 2
    result = compare(english, chinese)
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
