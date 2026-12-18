#!/usr/bin/env python3
"""Validate a generated docs/prd.md file for structure, IDs, placeholders, and gate status."""

import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "1. Overview and problem statement",
    "2. Goals and success metrics",
    "3. Non-goals",
    "4. Users and roles",
    "5. User stories with acceptance criteria",
    "6. Functional requirements (FR-#)",
    "7. Non-functional requirements (NFR-#)",
    "8. Integrations and data",
    "9. Assumptions and constraints",
    "10. Risks and dependencies",
    "11. Milestones",
    "12. Gaps",
]

PLACEHOLDER_PATTERNS = [
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"\[Project Name\]"),
    re.compile(r"\[TODO[^\]]*\]", re.IGNORECASE),
    re.compile(r"\[Draft \| Approved\]"),
    re.compile(r"\[YYYY-MM-DD\]"),
    re.compile(r"\[path to source idea file\]"),
    re.compile(r"\[v1\]"),
    re.compile(r"\[Primary metric name\]"),
    re.compile(r"\[Guardrail metric name\]"),
    re.compile(r"\[Role name\]"),
    re.compile(r"\[Story Title\]"),
    re.compile(r"\[Actor/system\]"),
    re.compile(r"\[System/action\]"),
    re.compile(r"\[External system or API\]"),
    re.compile(r"\[Data type\]"),
    re.compile(r"\[Risk or external dependency\]"),
    re.compile(r"\[Milestone Title\]"),
]

FR_DEF_PATTERN = re.compile(r"^\s*(?:[-*]|\d+\.|\#{2,4})\s*(?:\*\*)?FR-(\d+)\b(.*)$")
NFR_DEF_PATTERN = re.compile(r"^\s*(?:[-*]|\d+\.|\#{2,4})\s*(?:\*\*)?NFR-(\d+)\b(.*)$")

PRIORITY_TAG_PATTERN = re.compile(r"`?\[(Must|Should|Could)\]`?", re.IGNORECASE)
MILESTONE_TAG_PATTERN = re.compile(r"`?\[M\d+\]`?", re.IGNORECASE)
STORY_TAG_PATTERN = re.compile(r"`?\[US-\d+\]`?", re.IGNORECASE)


def normalize_heading(line: str) -> str:
    """Strip leading markdown hashes, backticks, and whitespace for comparison."""
    stripped = re.sub(r"^#+\s*", "", line).strip()
    return stripped.replace("`", "")


def extract_section_body(content: str, section_prefix: str) -> str | None:
    """Extract the body of a numbered ## section up to the next ## heading or EOF."""
    lines = content.splitlines()
    in_section = False
    body_lines: list[str] = []

    for line in lines:
        if line.startswith("## "):
            if in_section:
                break
            if normalize_heading(line).startswith(section_prefix):
                in_section = True
                continue
        elif in_section:
            body_lines.append(line)

    if not in_section:
        return None
    return "\n".join(body_lines).strip()


def check_sequential_ids(
    ids: list[int], prefix: str, errors: list[str]
) -> None:
    """Verify extracted requirement numbers are unique and sequential starting at 1."""
    if not ids:
        return

    seen: set[int] = set()
    for num in ids:
        if num in seen:
            errors.append(f"Duplicate {prefix} ID: {prefix}-{num}")
        seen.add(num)

    expected = 1
    for num in sorted(seen):
        if num != expected:
            errors.append(
                f"{prefix} numbering gap/mismatch: expected {prefix}-{expected}, found {prefix}-{num}"
            )
            expected = num
        expected += 1


def format_id_summary(nums: list[int], prefix: str) -> str:
    """Format a list of IDs concisely (e.g., FR-1..FR-5 or FR-1, FR-3)."""
    if not nums:
        return ""
    if len(nums) <= 3:
        return ", ".join(f"{prefix}-{n}" for n in nums)
    return f"{prefix}-{nums[0]}..{prefix}-{nums[-1]}"


def validate_file(path: Path) -> tuple[bool, list[str], list[str], str]:
    """Return (is_valid, errors, warnings, gate_status)."""
    errors: list[str] = []
    warnings: list[str] = []

    if not path.exists():
        return False, [f"File not found: {path}"], warnings, "MISSING_FILE"

    content = path.read_text(encoding="utf-8").strip()
    if not content:
        return False, [f"File is empty: {path}"], warnings, "EMPTY_FILE"

    lines = content.splitlines()
    h2_headings = [normalize_heading(line) for line in lines if line.startswith("## ")]

    # 1. Verify all 12 required sections exist in exact order.
    last_idx = -1
    for expected in REQUIRED_SECTIONS:
        if expected not in h2_headings:
            errors.append(f"Missing required section: '## {expected}'")
            continue
        idx = h2_headings.index(expected)
        if idx < last_idx:
            errors.append(f"Section out of order: '## {expected}'")
        last_idx = idx

    # 2. Check for unreplaced template placeholders.
    for pattern in PLACEHOLDER_PATTERNS:
        if pattern.search(content):
            errors.append(f"Unreplaced template placeholder found matching: {pattern.pattern}")

    # 3. Check metadata header (warnings only for backward compatibility).
    header_block = content.split("## 1.", 1)[0]
    if not re.search(r"\*\*Status:\*\*|^[-*]?\s*Status:", header_block, re.MULTILINE | re.IGNORECASE):
        warnings.append("Missing 'Status' metadata header (expected 'Status: Draft | Approved').")
    if not re.search(r"\*\*Date:\*\*|^[-*]?\s*Date:", header_block, re.MULTILINE | re.IGNORECASE):
        warnings.append("Missing 'Date' metadata header.")
    if not re.search(r"\*\*Version:\*\*|^[-*]?\s*Version:", header_block, re.MULTILINE | re.IGNORECASE):
        warnings.append("Missing 'Version' metadata header.")

    # 4. Check Key User Journeys guidance for multi-story PRDs (warning only).
    stories_body = extract_section_body(content, "5. User stories")
    if stories_body is not None:
        story_count = len(re.findall(r"^###\s+US-\d+\b", stories_body, re.MULTILINE))
        has_journey = (
            "key user journey" in stories_body.lower()
            or "```mermaid" in stories_body.lower()
        )
        if story_count >= 2 and not has_journey:
            warnings.append(
                "Section 5 has multiple user stories (US-#) without a 'Key User Journeys' subsection or Mermaid flow diagram."
            )

    # 5. Validate FR-# sequential IDs and optional traceability tags (warnings only).
    fr_body = extract_section_body(content, "6. Functional requirements")
    if fr_body is not None:
        fr_ids: list[int] = []
        missing_priority: list[int] = []
        missing_milestone: list[int] = []
        missing_story: list[int] = []

        for line in fr_body.splitlines():
            match = FR_DEF_PATTERN.match(line)
            if match:
                num = int(match.group(1))
                rest = match.group(2)
                fr_ids.append(num)
                if not PRIORITY_TAG_PATTERN.search(rest):
                    missing_priority.append(num)
                if not MILESTONE_TAG_PATTERN.search(rest):
                    missing_milestone.append(num)
                if not STORY_TAG_PATTERN.search(rest):
                    missing_story.append(num)

        if not fr_ids:
            warnings.append("No FR-# definitions found in section 6.")
        else:
            check_sequential_ids(fr_ids, "FR", errors)
            if missing_priority:
                warnings.append(
                    f"{len(missing_priority)} FR(s) missing [Must|Should|Could] tag "
                    f"({format_id_summary(missing_priority, 'FR')})."
                )
            if missing_milestone:
                warnings.append(
                    f"{len(missing_milestone)} FR(s) missing [M#] milestone tag "
                    f"({format_id_summary(missing_milestone, 'FR')})."
                )
            if missing_story:
                warnings.append(
                    f"{len(missing_story)} FR(s) missing [US-#] user story tag "
                    f"({format_id_summary(missing_story, 'FR')})."
                )

    # 5. Validate NFR-# sequential IDs.
    nfr_body = extract_section_body(content, "7. Non-functional requirements")
    if nfr_body is not None:
        nfr_ids: list[int] = []
        for line in nfr_body.splitlines():
            match = NFR_DEF_PATTERN.match(line)
            if match:
                nfr_ids.append(int(match.group(1)))

        if not nfr_ids:
            warnings.append("No NFR-# definitions found in section 7.")
        else:
            check_sequential_ids(nfr_ids, "NFR", errors)

    # 6. Check 12. Gaps gate status.
    gate_status = "UNKNOWN"
    gaps_body = extract_section_body(content, "12. Gaps")
    if gaps_body is not None:
        gaps_clean = re.sub(r"<!--.*?-->", "", gaps_body, flags=re.DOTALL).strip()
        if re.fullmatch(r"none\.?", gaps_clean, re.IGNORECASE):
            gate_status = "READY_FOR_ARCHITECTURE"
        elif not gaps_clean:
            errors.append("Section '## 12. Gaps' is empty; write 'None' or list unresolved gaps.")
            gate_status = "INVALID_GAPS"
        else:
            gate_status = "HAS_OPEN_GAPS"

    return len(errors) == 0, errors, warnings, gate_status


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate docs/prd.md structure, IDs, and architecture readiness.")
    parser.add_argument("path", nargs="?", default="docs/prd.md", help="Path to the PRD markdown file.")
    args = parser.parse_args()

    is_valid, errors, warnings, gate_status = validate_file(Path(args.path))

    if is_valid:
        warn_suffix = f" ({len(warnings)} warning(s))" if warnings else ""
        print(f"PASS: {args.path} | Gate status: {gate_status}{warn_suffix}")
        for warn in warnings:
            print(f"  WARN: {warn}")
        return 0

    print(f"FAIL: {args.path} | Gate status: {gate_status}")
    for err in errors:
        print(f"  ERROR: {err}")
    for warn in warnings:
        print(f"  WARN: {warn}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
