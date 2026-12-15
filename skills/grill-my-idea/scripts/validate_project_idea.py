#!/usr/bin/env python3
"""Validate a generated docs/project-idea.md file for structure and PRD readiness."""

import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "1. Overview & problem statement",
    "2. Users and roles",
    "3. Current process & proposed improvement",
    "4. Scope",
    "5. Non-goals",
    "6. Scale & performance",
    "7. Integrations and data sensitivity",
    "8. Compliance",
    "9. Success metrics",
    "10. Assumptions, risks, and constraints",
    "11. Open questions",
]

PLACEHOLDER_PATTERNS = [
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"\[Project Name\]"),
    re.compile(r"\[TODO[^\]]*\]", re.IGNORECASE),
]


def normalize_heading(line: str) -> str:
    """Strip leading markdown hashes and whitespace for comparison."""
    return re.sub(r"^#+\s*", "", line).strip()


def validate_file(path: Path) -> tuple[bool, list[str], str]:
    """Return (is_valid, errors, gate_status)."""
    errors: list[str] = []

    if not path.exists():
        return False, [f"File not found: {path}"], "MISSING_FILE"

    content = path.read_text(encoding="utf-8").strip()
    if not content:
        return False, [f"File is empty: {path}"], "EMPTY_FILE"

    lines = content.splitlines()
    h2_headings = [normalize_heading(line) for line in lines if line.startswith("## ")]

    # Verify all required sections exist in exact order.
    last_idx = -1
    for expected in REQUIRED_SECTIONS:
        if expected not in h2_headings:
            errors.append(f"Missing required section: '## {expected}'")
            continue
        idx = h2_headings.index(expected)
        if idx < last_idx:
            errors.append(f"Section out of order: '## {expected}'")
        last_idx = idx

    # Check for unreplaced template placeholders.
    for pattern in PLACEHOLDER_PATTERNS:
        if pattern.search(content):
            errors.append(f"Unreplaced template placeholder found matching: {pattern.pattern}")

    # Check Open questions gate status.
    gate_status = "UNKNOWN"
    open_q_match = re.search(
        r"^## 11\. Open questions\s*\n(.*)",
        content,
        re.MULTILINE | re.DOTALL,
    )
    if open_q_match:
        section_body = open_q_match.group(1).strip()
        if re.fullmatch(r"none\.?", section_body, re.IGNORECASE):
            gate_status = "READY_FOR_PRD"
        elif not section_body:
            errors.append("Section '## 11. Open questions' is empty; write 'None' or list unresolved items.")
            gate_status = "INVALID_OPEN_QUESTIONS"
        else:
            gate_status = "BLOCKED_BY_OPEN_QUESTIONS"

    return len(errors) == 0, errors, gate_status


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate docs/project-idea.md structure and PRD readiness.")
    parser.add_argument("path", nargs="?", default="docs/project-idea.md", help="Path to the project-idea markdown file.")
    args = parser.parse_args()

    is_valid, errors, gate_status = validate_file(Path(args.path))

    if is_valid:
        print(f"PASS: {args.path} | Gate status: {gate_status}")
        return 0

    print(f"FAIL: {args.path} | Gate status: {gate_status}")
    for err in errors:
        print(f"  - {err}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
