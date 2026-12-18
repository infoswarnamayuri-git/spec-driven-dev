#!/usr/bin/env python3
"""Validate milestone plans (m#-plan.md) and verification reports (m#-verification.md)."""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

PLAN_PLACEHOLDER_PATTERNS = [
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"\[TODO[^\]]*\]", re.IGNORECASE),
    re.compile(r"\[M#\]"),
    re.compile(r"\[Milestone Title\]"),
    re.compile(r"\[YYYY-MM-DD\]"),
    re.compile(r"\[<40-char git SHA[^\]]*\]"),
    re.compile(r"\[<branch-name>\]"),
    re.compile(r"\[Draft \| Approved \| In Progress \| Completed\]"),
    re.compile(r"\[Concrete, zero-decision outcome\]"),
    re.compile(r"\[Specific test file/function[^\]]*\]"),
    re.compile(r"\[Empty / Error / Boundary[^\]]*\]"),
    re.compile(r"\[Exact `AGENTS\.md` checks passing\]"),
    re.compile(r"\bpath/to/(?:new_file|existing_file)\.ext\b"),
]

REPORT_PLACEHOLDER_PATTERNS = [
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"\[TODO[^\]]*\]", re.IGNORECASE),
    re.compile(r"\[M#\]"),
    re.compile(r"\[Milestone Title\]"),
    re.compile(r"\[YYYY-MM-DD\]"),
    re.compile(r"\[<40-char git SHA[^\]]*\]"),
    re.compile(r"\[READY_FOR_CODE_REVIEW \| BLOCKED\]"),
    re.compile(r"\[PASS — all changed/untracked[^\]]*\]"),
    re.compile(r"\[exact (?:test|coverage|lint|type-check|security) command[^\]]*\]", re.IGNORECASE),
    re.compile(r"\[e\.g\., [^\]]+\]"),
    re.compile(r"\bpath/to/impl\.ext\b"),
]

VALID_PLAN_STATUSES = {"draft", "approved", "in progress", "completed"}
VALID_GATE_VERDICTS = {"READY_FOR_CODE_REVIEW", "BLOCKED"}

FR_ID_PATTERN = re.compile(r"\bFR-(\d+)\b")
NFR_ID_PATTERN = re.compile(r"\bNFR-(\d+)\b")
REQ_ID_PATTERN = re.compile(r"\b(?:FR|NFR)-\d+\b")
ADR_ID_PATTERN = re.compile(r"\bADR-\d{4}\b")

PRD_FR_DEF_PATTERN = re.compile(r"^\s*(?:[-*]|\d+\.|\#{2,4})\s*(?:\*\*)?FR-(\d+)\b(.*)$")
PRD_NFR_DEF_PATTERN = re.compile(r"^\s*(?:[-*]|\d+\.|\#{2,4})\s*(?:\*\*)?NFR-(\d+)\b(.*)$")
PRD_MILESTONE_TAG_PATTERN = re.compile(r"`?\[(M\d+)\]`?", re.IGNORECASE)
PRD_RETIRED_TAG_PATTERN = re.compile(r"`?\[(?:Deprecated|Superseded)\b[^\]]*\]`?", re.IGNORECASE)

TASK_HEADING_PATTERN = re.compile(
    r"^\s*-\s*\[([ xX])\]\s*\*\*T(\d+)\s*(?:[—–-]|[:.])\s*(.+?)\*\*\s*$"
)
NON_HAPPY_KEYWORDS_PATTERN = re.compile(
    r"(?:non-happy\s*path|error|empty|boundary|unauthorized|forbidden|offline|"
    r"retry|fallback|timeout|invalid|mismatch|reject|denied|401|403|404|409|422|500)",
    re.IGNORECASE,
)
MANUAL_DEVICE_PATTERN = re.compile(r"Manual/Device\s*:", re.IGNORECASE)


def extract_in_scope_text(scope_section: str) -> str:
    """Return Scope & Traceability text excluding 'Out of Scope' heading/bullet blocks."""
    kept: list[str] = []
    skip_mode: str | None = None  # "heading" | "bullet"
    for line in scope_section.splitlines():
        if re.match(r"^\s*#{3,6}\s*Out of Scope\b", line, re.IGNORECASE):
            skip_mode = "heading"
            continue
        if re.match(r"^\s*(?:[-*]\s*)?\*\*Out of Scope\b", line, re.IGNORECASE):
            skip_mode = "bullet"
            continue
        if skip_mode == "heading":
            if re.match(r"^\s*#{2,6}\s+", line):
                skip_mode = None
            else:
                continue
        elif skip_mode == "bullet":
            if re.match(r"^[-*]\s+\*\*", line) or re.match(r"^\s*#{2,6}\s+", line):
                skip_mode = None
            else:
                continue
        kept.append(line)
    return "\n".join(kept)


def normalize_heading(line: str) -> str:
    """Strip leading markdown hashes, backticks, and whitespace."""
    stripped = re.sub(r"^#+\s*", "", line).strip()
    return stripped.replace("`", "")


def extract_h2_section(content: str, title_substring: str) -> str | None:
    """Extract body of the first ## section whose normalized title contains title_substring."""
    lines = content.splitlines()
    in_section = False
    body: list[str] = []
    target = title_substring.lower()

    for line in lines:
        if line.startswith("## "):
            if in_section:
                break
            if target in normalize_heading(line).lower():
                in_section = True
                continue
        elif in_section:
            body.append(line)

    if not in_section:
        return None
    return "\n".join(body).strip()


def extract_metadata_value(content: str, key: str) -> str | None:
    """Extract a `- **Key:** value` or `**Key:** value` metadata field from header."""
    pattern = re.compile(
        rf"^\s*(?:[-*]\s*)?\*\*{re.escape(key)}:\*\*\s*(.+?)\s*$",
        re.MULTILINE | re.IGNORECASE,
    )
    match = pattern.search(content)
    if not match:
        return None
    return match.group(1).strip().strip("`")


def check_placeholders(
    content: str, patterns: list[re.Pattern[str]], label: str, errors: list[str]
) -> None:
    """Report an error for any unreplaced template placeholder."""
    for pattern in patterns:
        if pattern.search(content):
            errors.append(f"{label}: unreplaced template placeholder matching {pattern.pattern}")


def infer_milestone_id(plan_path: Path, plan_content: str, cli_milestone: str | None) -> str | None:
    """Determine target milestone ID (e.g., M1) from CLI, metadata, or filename."""
    if cli_milestone:
        m = re.match(r"^M?(\d+)$", cli_milestone.strip(), re.IGNORECASE)
        return f"M{m.group(1)}" if m else cli_milestone.strip().upper()

    meta_m = extract_metadata_value(plan_content, "Milestone")
    if meta_m:
        m = re.search(r"\bM(\d+)\b", meta_m, re.IGNORECASE)
        if m:
            return f"M{m.group(1)}"

    fname_m = re.search(r"\bm(\d+)[_-]?plan\.md$", plan_path.name, re.IGNORECASE)
    if fname_m:
        return f"M{fname_m.group(1)}"
    return None


def parse_allowlist(plan_content: str) -> tuple[bool, list[str], list[str]]:
    """Parse Create/Modify/Delete entries from '## 2. Write Allowlist'.

    Returns (section_found, entries, missing_subsections).
    """
    section = extract_h2_section(plan_content, "Write Allowlist")
    if section is None:
        return False, [], ["Create", "Modify", "Delete"]

    subsections: dict[str, list[str]] = {"create": [], "modify": [], "delete": []}
    current_sub: str | None = None

    for line in section.splitlines():
        stripped = line.strip()
        if stripped.startswith("### "):
            heading = stripped[4:].strip().lower()
            if heading in subsections:
                current_sub = heading
            else:
                current_sub = None
            continue

        if current_sub is not None and stripped.startswith(("-", "*")):
            item = re.sub(r"^[-*]\s*", "", stripped).strip()
            # Strip trailing annotations like "— description" or "(reason)"
            if item.startswith("`") and "`" in item[1:]:
                item = item[1 : item.index("`", 1)]
            else:
                item = re.split(r"\s+[—–-]\s+|\s+\(", item, maxsplit=1)[0].strip()
            item = item.strip("`").strip()
            if item and item.lower() not in {"none", "none.", "n/a"}:
                subsections[current_sub].append(item.replace("\\", "/").lstrip("./"))

    found_subs = {
        line[4:].strip().lower()
        for line in section.splitlines()
        if line.strip().startswith("### ")
    }
    missing_subs = [
        name.title() for name in ("create", "modify", "delete") if name not in found_subs
    ]
    all_entries = subsections["create"] + subsections["modify"] + subsections["delete"]
    return True, all_entries, missing_subs


def parse_tasks(plan_content: str) -> tuple[bool, list[dict[str, object]]]:
    """Parse `- [ ] **T1 — Title**` task blocks from Ordered Tasks section."""
    section = extract_h2_section(plan_content, "Ordered Tasks")
    if section is None:
        return False, []

    tasks: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    body_lines: list[str] = []

    for line in section.splitlines():
        match = TASK_HEADING_PATTERN.match(line)
        if match:
            if current is not None:
                current["body"] = "\n".join(body_lines)
                tasks.append(current)
            current = {
                "checked": match.group(1).lower() == "x",
                "num": int(match.group(2)),
                "title": match.group(3).strip(),
            }
            body_lines = []
        elif current is not None:
            body_lines.append(line)

    if current is not None:
        current["body"] = "\n".join(body_lines)
        tasks.append(current)

    return True, tasks


def extract_prd_info(
    prd_content: str,
) -> tuple[set[str], set[str], dict[str, set[str]], bool, str | None]:
    """Extract FR-#, NFR-#, [M#] tags per FR, whether PRD uses [M#] tags, and §12 Gaps."""
    fr_ids: set[str] = set()
    nfr_ids: set[str] = set()
    milestone_to_frs: dict[str, set[str]] = {}
    has_milestone_tags = False

    fr_section = extract_h2_section(prd_content, "Functional requirements") or prd_content
    for line in fr_section.splitlines():
        m = PRD_FR_DEF_PATTERN.match(line)
        if m:
            fr_id = f"FR-{m.group(1)}"
            fr_ids.add(fr_id)
            rest = m.group(2)
            tags = PRD_MILESTONE_TAG_PATTERN.findall(rest)
            if tags:
                has_milestone_tags = True
                if not PRD_RETIRED_TAG_PATTERN.search(rest):
                    for tag in tags:
                        m_key = tag.upper()
                        milestone_to_frs.setdefault(m_key, set()).add(fr_id)

    nfr_section = extract_h2_section(prd_content, "Non-functional requirements") or prd_content
    for line in nfr_section.splitlines():
        m = PRD_NFR_DEF_PATTERN.match(line)
        if m:
            nfr_ids.add(f"NFR-{m.group(1)}")

    gaps_section = extract_h2_section(prd_content, "12. Gaps")
    if gaps_section is None:
        gaps_section = extract_h2_section(prd_content, "Gaps")

    return fr_ids, nfr_ids, milestone_to_frs, has_milestone_tags, gaps_section


def validate_plan(
    plan_path: Path, prd_path: Path | None, cli_milestone: str | None
) -> tuple[bool, list[str], list[str], str]:
    """Validate a milestone plan file. Returns (is_valid, errors, warnings, summary)."""
    errors: list[str] = []
    warnings: list[str] = []

    if not plan_path.exists():
        return False, [f"Plan file not found: {plan_path}"], warnings, "MISSING_PLAN"

    content = plan_path.read_text(encoding="utf-8")
    if not content.strip():
        return False, [f"Plan file is empty: {plan_path}"], warnings, "EMPTY_PLAN"

    check_placeholders(content, PLAN_PLACEHOLDER_PATTERNS, plan_path.name, errors)

    # Metadata header checks
    milestone_id = infer_milestone_id(plan_path, content, cli_milestone)
    meta_milestone = extract_metadata_value(content, "Milestone")
    if not meta_milestone:
        errors.append(f"{plan_path.name}: missing '- **Milestone:** M#' metadata")
    elif cli_milestone and milestone_id and milestone_id not in meta_milestone.upper():
        errors.append(
            f"{plan_path.name}: Milestone metadata '{meta_milestone}' does not match --milestone {milestone_id}"
        )

    status = extract_metadata_value(content, "Status")
    if not status:
        errors.append(f"{plan_path.name}: missing '- **Status:**' metadata")
    elif status.lower() not in VALID_PLAN_STATUSES:
        errors.append(
            f"{plan_path.name}: invalid Status '{status}' (expected Draft | Approved | In Progress | Completed)"
        )

    baseline = extract_metadata_value(content, "Baseline")
    if not baseline:
        errors.append(f"{plan_path.name}: missing '- **Baseline:**' metadata")
    elif baseline not in {"INITIAL_COMMIT", "NO_GIT"} and not re.fullmatch(
        r"[0-9a-fA-F]{7,40}", baseline
    ):
        errors.append(
            f"{plan_path.name}: invalid Baseline '{baseline}' (expected 7-40 hex SHA, INITIAL_COMMIT, or NO_GIT)"
        )

    branch = extract_metadata_value(content, "Branch")
    if not branch:
        errors.append(f"{plan_path.name}: missing '- **Branch:**' metadata")

    # Section 1: Scope & Traceability
    scope_section = extract_h2_section(content, "Scope & Traceability")
    if scope_section is None:
        errors.append(f"{plan_path.name}: missing required section '## 1. Scope & Traceability'")
        scope_text = ""
    else:
        scope_text = scope_section
        if not REQ_ID_PATTERN.search(scope_text):
            errors.append(
                f"{plan_path.name}: Scope & Traceability must list at least one FR-# or NFR-#"
            )

    # Section 2: Write Allowlist
    has_allowlist, allowlist_entries, missing_subs = parse_allowlist(content)
    if not has_allowlist:
        errors.append(f"{plan_path.name}: missing required section '## 2. Write Allowlist'")
    else:
        if missing_subs:
            errors.append(
                f"{plan_path.name}: Write Allowlist missing subsection(s): {', '.join(missing_subs)}"
            )
        if not allowlist_entries:
            warnings.append(
                f"{plan_path.name}: Write Allowlist has no file entries under Create/Modify/Delete"
            )

    # Section 3: Ordered Tasks
    has_tasks, tasks = parse_tasks(content)
    if not has_tasks:
        errors.append(f"{plan_path.name}: missing required section '## 3. Ordered Tasks'")
    elif not tasks:
        errors.append(
            f"{plan_path.name}: no tasks found (expected '- [ ] **T1 — ...**' format)"
        )
    else:
        seen_nums: set[int] = set()
        expected = 1
        for task in tasks:
            num = int(task["num"])  # type: ignore[arg-type]
            if num in seen_nums:
                errors.append(f"{plan_path.name}: duplicate task number T{num}")
            seen_nums.add(num)

        for num in sorted(seen_nums):
            if num != expected:
                errors.append(
                    f"{plan_path.name}: task numbering gap/mismatch: expected T{expected}, found T{num}"
                )
                expected = num
            expected += 1

        for task in tasks:
            num = task["num"]
            body = str(task["body"])
            traces_m = re.search(r"^\s*[-*]?\s*\*\*Traces to:\*\*\s*(.*)$", body, re.IGNORECASE | re.MULTILINE)
            if not traces_m:
                errors.append(f"{plan_path.name}: T{num} missing '**Traces to:**'")
            elif not (REQ_ID_PATTERN.search(traces_m.group(1)) or ADR_ID_PATTERN.search(traces_m.group(1))):
                errors.append(
                    f"{plan_path.name}: T{num} 'Traces to' must reference FR-#, NFR-#, or ADR-NNNN"
                )

            if not re.search(r"\*\*Files:\*\*", body, re.IGNORECASE):
                errors.append(f"{plan_path.name}: T{num} missing '**Files:**'")

            if not re.search(
                r"\*\*(?:Tests\s*/\s*Verification|Verification|Tests):\*\*", body, re.IGNORECASE
            ):
                errors.append(f"{plan_path.name}: T{num} missing '**Tests / Verification:**'")
            else:
                has_non_happy = bool(NON_HAPPY_KEYWORDS_PATTERN.search(body))
                has_manual = bool(MANUAL_DEVICE_PATTERN.search(body))
                if not has_non_happy and not has_manual:
                    errors.append(
                        f"{plan_path.name}: T{num} must include a Non-happy path test case or Manual/Device verification"
                    )

    # PRD Cross-Validation
    if prd_path is not None:
        if not prd_path.exists():
            errors.append(f"PRD file not found: {prd_path}")
        else:
            prd_content = prd_path.read_text(encoding="utf-8")
            prd_frs, prd_nfrs, m_to_frs, has_m_tags, gaps_section = extract_prd_info(prd_content)

            plan_frs = set(f"FR-{n}" for n in FR_ID_PATTERN.findall(content))
            plan_nfrs = set(f"NFR-{n}" for n in NFR_ID_PATTERN.findall(content))
            in_scope_text = extract_in_scope_text(scope_text)
            task_bodies_text = "\n".join(str(t["body"]) for t in tasks)
            in_scope_source = f"{in_scope_text}\n{task_bodies_text}"
            in_scope_frs = set(f"FR-{n}" for n in FR_ID_PATTERN.findall(in_scope_source))
            in_scope_nfrs = set(f"NFR-{n}" for n in NFR_ID_PATTERN.findall(in_scope_source))

            # Check §12 Gaps
            if gaps_section is not None:
                cleaned_gaps = re.sub(r"<!--.*?-->", "", gaps_section, flags=re.DOTALL).strip()
                if cleaned_gaps and cleaned_gaps.lower() not in {"none", "none.", "n/a"}:
                    gap_lines = [
                        ln.strip()
                        for ln in cleaned_gaps.splitlines()
                        if ln.strip() and not ln.strip().startswith("#")
                    ]
                    affecting = []
                    for ln in gap_lines:
                        if milestone_id and re.search(rf"\b{re.escape(milestone_id)}\b", ln, re.IGNORECASE):
                            affecting.append(ln)
                        elif any(
                            re.search(rf"\b{re.escape(rid)}\b", ln)
                            for rid in (in_scope_frs | in_scope_nfrs)
                        ):
                            affecting.append(ln)
                    if affecting:
                        errors.append(
                            f"PRD §12 Gaps has unresolved item(s) affecting {milestone_id or 'this milestone'}: {affecting[0]}"
                        )
                    else:
                        warnings.append(
                            "PRD §12 Gaps is non-empty; confirm none of the listed gaps affect this milestone."
                        )

            # Check unknown FR/NFR IDs referenced in plan
            if prd_frs:
                unknown_frs = sorted(plan_frs - prd_frs, key=lambda s: int(s.split("-")[1]))
                if unknown_frs:
                    errors.append(
                        f"{plan_path.name}: references unknown PRD FR ID(s): {', '.join(unknown_frs)}"
                    )
            if prd_nfrs:
                unknown_nfrs = sorted(plan_nfrs - prd_nfrs, key=lambda s: int(s.split("-")[1]))
                if unknown_nfrs:
                    errors.append(
                        f"{plan_path.name}: references unknown PRD NFR ID(s): {', '.join(unknown_nfrs)}"
                    )

            # Backward-compatible [M#] tag completeness check
            if not has_m_tags:
                warnings.append(
                    "Legacy PRD without [M#] tags on FR-# lines; skipping automatic milestone-to-FR completeness check."
                )
            elif milestone_id and milestone_id.upper() in m_to_frs:
                expected_frs = m_to_frs[milestone_id.upper()]
                missing_frs = sorted(
                    expected_frs - in_scope_frs, key=lambda s: int(s.split("-")[1])
                )
                if missing_frs:
                    errors.append(
                        f"{plan_path.name}: PRD {milestone_id} FR(s) missing from plan: {', '.join(missing_frs)}"
                    )

    summary = f"milestone={milestone_id or '?'}, tasks={len(tasks)}, allowlist={len(allowlist_entries)}"
    return len(errors) == 0, errors, warnings, summary


def normalize_rel_path(path: Path, root: Path) -> str:
    """Return POSIX relative path from root if inside root, else normalized POSIX string."""
    try:
        rel = path.resolve().relative_to(root.resolve())
        return rel.as_posix()
    except ValueError:
        return path.as_posix().replace("\\", "/").lstrip("./")


def matches_allowlist(rel_path: str, allowlist: list[str]) -> bool:
    """Check if rel_path matches any exact path, directory prefix, or glob in allowlist."""
    norm = rel_path.replace("\\", "/").lstrip("./")
    for pattern in allowlist:
        pat = pattern.replace("\\", "/").lstrip("./")
        if not pat:
            continue
        if norm == pat:
            return True
        if pat.endswith("/") and norm.startswith(pat):
            return True
        if fnmatch.fnmatch(norm, pat):
            return True
        # Handle ** glob (e.g. src/**/*.py matching src/app.py and src/a/b/app.py, or **/*.py matching app.py)
        if "**" in pat:
            regex_body = re.escape(pat)
            regex_body = regex_body.replace(r"\*\*/", "(?:.*/)?")
            regex_body = regex_body.replace(r"/\*\*", "(?:/.*)?")
            regex_body = regex_body.replace(r"\*\*", ".*")
            regex_body = regex_body.replace(r"\*", "[^/]*")
            if re.match(f"^{regex_body}$", norm):
                return True
    return False


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str] | None:
    """Run git command safely, returning None if git executable is unavailable."""
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except FileNotFoundError:
        return None


def parse_porcelain_paths(output: str) -> list[str]:
    """Parse paths from `git status --porcelain` without stripping status leading spaces."""
    paths: list[str] = []
    for line in output.splitlines():
        if len(line) < 4:
            continue
        raw = line[3:]
        if " -> " in raw:
            raw = raw.split(" -> ", 1)[1]
        raw = raw.strip()
        if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
            raw = raw[1:-1]
        if raw:
            paths.append(raw.replace("\\", "/").lstrip("./"))
    return paths


def check_git_allowlist(
    root: Path,
    base: str | None,
    allowlist: list[str],
    implicit_allowed: set[str],
    strict: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    """Compare git diff + untracked files against Write Allowlist."""
    inside = run_git(root, ["rev-parse", "--is-inside-work-tree"])
    if inside is None or inside.returncode != 0 or inside.stdout.strip() != "true":
        warnings.append(
            f"Not a git repository ({root}); skipping git diff / untracked file allowlist check."
        )
        return

    changed_files: set[str] = set()

    # Always inspect working tree & untracked files (-uall lists individual files inside new dirs)
    status_res = run_git(root, ["-c", "core.quotepath=false", "status", "--porcelain", "-uall"])
    if status_res is not None and status_res.returncode == 0:
        changed_files.update(parse_porcelain_paths(status_res.stdout))

    # Inspect committed diff from baseline if valid commit SHA
    if not base or base in {"INITIAL_COMMIT", "NO_GIT"}:
        warnings.append(
            f"Baseline '{base or 'unset'}' is not a git commit SHA; checked working-tree/untracked files only."
        )
    else:
        verify_res = run_git(root, ["rev-parse", "--verify", f"{base}^{{commit}}"])
        if verify_res is None or verify_res.returncode != 0:
            warnings.append(
                f"Baseline '{base}' could not be resolved as a git commit; checked working-tree/untracked files only."
            )
        else:
            diff_res = run_git(
                root, ["-c", "core.quotepath=false", "diff", "--name-only", f"{base}..HEAD"]
            )
            if diff_res is not None and diff_res.returncode == 0:
                for line in diff_res.stdout.splitlines():
                    p = line.strip().replace("\\", "/").lstrip("./")
                    if p:
                        changed_files.add(p)

    violations = sorted(
        f
        for f in changed_files
        if f not in implicit_allowed and not matches_allowlist(f, allowlist)
    )
    for v in violations:
        msg = f"File outside Write Allowlist: {v}"
        if strict:
            errors.append(msg)
        else:
            warnings.append(msg)


def validate_verify(
    plan_path: Path,
    report_path: Path,
    root: Path,
    cli_base: str | None,
    strict_allowlist: bool,
) -> tuple[bool, list[str], list[str], str]:
    """Validate milestone completion, verification report, and git Write Allowlist boundary."""
    errors: list[str] = []
    warnings: list[str] = []

    if not plan_path.exists():
        return False, [f"Plan file not found: {plan_path}"], warnings, "MISSING_PLAN"
    if not report_path.exists():
        return False, [f"Verification report not found: {report_path}"], warnings, "MISSING_REPORT"

    plan_content = plan_path.read_text(encoding="utf-8")
    report_content = report_path.read_text(encoding="utf-8")

    if not plan_content.strip():
        errors.append(f"Plan file is empty: {plan_path}")
    if not report_content.strip():
        errors.append(f"Verification report is empty: {report_path}")
        return False, errors, warnings, "EMPTY_REPORT"

    check_placeholders(report_content, REPORT_PLACEHOLDER_PATTERNS, report_path.name, errors)

    # Plan completion checks
    plan_status = extract_metadata_value(plan_content, "Status")
    if not plan_status or plan_status.lower() != "completed":
        errors.append(
            f"{plan_path.name}: Status must be 'Completed' before final verification (found '{plan_status or 'missing'}')"
        )

    has_tasks, tasks = parse_tasks(plan_content)
    if not has_tasks or not tasks:
        errors.append(f"{plan_path.name}: no tasks found in Ordered Tasks")
    else:
        unchecked = [f"T{t['num']}" for t in tasks if not t["checked"]]
        if unchecked:
            errors.append(
                f"{plan_path.name}: unchecked task(s) remain: {', '.join(unchecked)}"
            )

    # Report metadata & Gate Verdict
    plan_milestone = infer_milestone_id(plan_path, plan_content, None)
    report_milestone = extract_metadata_value(report_content, "Milestone")
    if not report_milestone:
        errors.append(f"{report_path.name}: missing '- **Milestone:**' metadata")
    elif plan_milestone and plan_milestone not in report_milestone.upper():
        errors.append(
            f"{report_path.name}: Milestone '{report_milestone}' does not match plan '{plan_milestone}'"
        )

    plan_baseline = extract_metadata_value(plan_content, "Baseline")
    report_baseline = extract_metadata_value(report_content, "Baseline")
    effective_base = cli_base or report_baseline or plan_baseline
    if not report_baseline:
        errors.append(f"{report_path.name}: missing '- **Baseline:**' metadata")
    else:
        if report_baseline not in {"INITIAL_COMMIT", "NO_GIT"} and not re.fullmatch(
            r"[0-9a-fA-F]{7,40}", report_baseline
        ):
            errors.append(
                f"{report_path.name}: invalid Baseline '{report_baseline}' (expected 7-40 hex SHA, INITIAL_COMMIT, or NO_GIT)"
            )
        if cli_base and report_baseline != cli_base:
            errors.append(
                f"{report_path.name}: Baseline '{report_baseline}' does not match --base '{cli_base}'"
            )
        elif (
            plan_baseline
            and report_baseline != plan_baseline
            and not report_baseline.startswith(plan_baseline)
            and not plan_baseline.startswith(report_baseline)
        ):
            errors.append(
                f"{report_path.name}: Baseline '{report_baseline}' does not match plan Baseline '{plan_baseline}'"
            )

    verdict = extract_metadata_value(report_content, "Gate Verdict")
    if not verdict:
        errors.append(f"{report_path.name}: missing '- **Gate Verdict:**' metadata")
    elif verdict not in VALID_GATE_VERDICTS:
        errors.append(
            f"{report_path.name}: invalid Gate Verdict '{verdict}' (expected READY_FOR_CODE_REVIEW | BLOCKED)"
        )
    elif verdict == "BLOCKED":
        errors.append(f"{report_path.name}: Gate Verdict is BLOCKED")

    # Requirement Traceability Matrix check
    scope_section = extract_h2_section(plan_content, "Scope & Traceability") or ""
    in_scope_text = extract_in_scope_text(scope_section)
    scope_reqs = sorted(set(REQ_ID_PATTERN.findall(in_scope_text)))
    matrix_section = extract_h2_section(report_content, "Requirement Traceability Matrix")
    if matrix_section is None:
        errors.append(
            f"{report_path.name}: missing required section '## 1. Requirement Traceability Matrix'"
        )
    else:
        for req_id in scope_reqs:
            if not re.search(rf"\b{re.escape(req_id)}\b", matrix_section):
                errors.append(
                    f"{report_path.name}: Requirement Traceability Matrix missing in-scope {req_id}"
                )
        if verdict == "READY_FOR_CODE_REVIEW":
            for line in matrix_section.splitlines():
                if line.strip().startswith("|") and not line.strip().startswith("| :---"):
                    if re.search(r"\b(?:FAIL|TODO|BLOCKED)\b", line, re.IGNORECASE):
                        errors.append(
                            f"{report_path.name}: Traceability Matrix contains non-passing row while verdict is READY_FOR_CODE_REVIEW: {line.strip()}"
                        )

    # Scope & File Boundary section
    if extract_h2_section(report_content, "Scope & File Boundary Check") is None:
        errors.append(
            f"{report_path.name}: missing required section '## 2. Scope & File Boundary Check'"
        )

    # Fresh Verification Evidence check
    evidence_section = extract_h2_section(report_content, "Fresh Verification Evidence")
    if evidence_section is None:
        errors.append(
            f"{report_path.name}: missing required section '## 3. Fresh Verification Evidence'"
        )
    else:
        table_rows = [
            ln.strip()
            for ln in evidence_section.splitlines()
            if ln.strip().startswith("|")
            and not re.match(r"^\|\s*:?---", ln.strip())
            and not re.search(r"\|\s*Check\s*\|\s*Command\s*\|", ln, re.IGNORECASE)
        ]
        if not table_rows:
            errors.append(
                f"{report_path.name}: Fresh Verification Evidence must contain at least one executed command row"
            )
        elif verdict == "READY_FOR_CODE_REVIEW":
            for row in table_rows:
                cols = [c.strip().strip("`") for c in row.strip("|").split("|")]
                if len(cols) >= 3:
                    cmd_col = cols[1]
                    exit_col = cols[2]
                    if not cmd_col or cmd_col.lower() in {"n/a", "tbd", "none", "-"}:
                        errors.append(
                            f"{report_path.name}: Fresh Verification Evidence missing executed command for: {cols[0]}"
                        )
                    if exit_col != "0":
                        errors.append(
                            f"{report_path.name}: non-zero or invalid exit code ({exit_col or 'empty'}) in Fresh Verification Evidence while READY_FOR_CODE_REVIEW: {cols[0]}"
                        )

        # Manual / Device check (validate all Status entries)
        manual_statuses = list(
            re.finditer(r"^\s*[-*]\s*\*\*Status:\*\*\s*(.+?)\s*$", evidence_section, re.MULTILINE)
        )
        evidence_entries = list(
            re.finditer(
                r"^\s*[-*]\s*\*\*Evidence\s*/\s*Instructions:\*\*\s*(.+?)\s*$",
                evidence_section,
                re.MULTILINE,
            )
        )
        plan_has_manual = bool(MANUAL_DEVICE_PATTERN.search(plan_content))
        if plan_has_manual and not manual_statuses:
            errors.append(
                f"{report_path.name}: plan includes Manual/Device verification but report is missing Manual/Device Status"
            )
        for idx, status_m in enumerate(manual_statuses):
            m_status = status_m.group(1).strip().strip("`")
            if m_status not in {"N/A", "None", "PASS", "PENDING_MANUAL"}:
                errors.append(
                    f"{report_path.name}: Manual/Device Status must be PASS, PENDING_MANUAL, or N/A (found '{m_status}')"
                )
            elif m_status in {"N/A", "None"} and plan_has_manual and idx == 0 and len(manual_statuses) == 1:
                errors.append(
                    f"{report_path.name}: plan includes Manual/Device verification but report Status is '{m_status}' (expected PASS or PENDING_MANUAL)"
                )
            elif m_status in {"PASS", "PENDING_MANUAL"}:
                # Find nearest Evidence / Instructions after this Status
                ev_m = next((e for e in evidence_entries if e.start() > status_m.end()), None)
                if not ev_m or ev_m.group(1).strip().lower() in {"", "n/a", "none", "tbd"}:
                    errors.append(
                        f"{report_path.name}: Manual/Device Status is {m_status} but Evidence / Instructions is empty"
                    )

    # Git diff & untracked check against Write Allowlist
    _, allowlist_entries, _ = parse_allowlist(plan_content)
    implicit_allowed = {
        normalize_rel_path(plan_path, root),
        normalize_rel_path(report_path, root),
    }
    check_git_allowlist(
        root=root,
        base=effective_base,
        allowlist=allowlist_entries,
        implicit_allowed=implicit_allowed,
        strict=strict_allowlist,
        errors=errors,
        warnings=warnings,
    )

    summary = f"verdict={verdict or 'MISSING'}, baseline={effective_base or 'NONE'}"
    return len(errors) == 0, errors, warnings, summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate milestone plans and verification reports."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="Validate docs/milestones/m#-plan.md")
    plan_parser.add_argument("plan_path", help="Path to milestone plan markdown file")
    plan_parser.add_argument(
        "--prd",
        default="docs/prd.md",
        help="Path to PRD file for cross-validation (default: docs/prd.md)",
    )
    plan_parser.add_argument(
        "--milestone",
        default=None,
        help="Target milestone ID (e.g., M1). Inferred from plan if omitted.",
    )

    verify_parser = subparsers.add_parser(
        "verify", help="Validate milestone completion, report, and Write Allowlist boundary"
    )
    verify_parser.add_argument("plan_path", help="Path to milestone plan markdown file")
    verify_parser.add_argument(
        "--report",
        required=True,
        help="Path to milestone verification report markdown file",
    )
    verify_parser.add_argument(
        "--root",
        default=".",
        help="Repository root directory for git boundary checks (default: .)",
    )
    verify_parser.add_argument(
        "--base",
        default=None,
        help="Baseline git commit SHA (defaults to Baseline in report/plan)",
    )
    verify_parser.add_argument(
        "--strict-allowlist",
        action="store_true",
        help="Treat files outside Write Allowlist as ERROR instead of WARN",
    )

    args = parser.parse_args()

    if args.command == "plan":
        ok, errors, warnings, summary = validate_plan(
            Path(args.plan_path),
            Path(args.prd) if args.prd else None,
            args.milestone,
        )
        label = "Milestone plan"
    else:
        ok, errors, warnings, summary = validate_verify(
            Path(args.plan_path),
            Path(args.report),
            Path(args.root).resolve(),
            args.base,
            args.strict_allowlist,
        )
        label = "Milestone verification"

    if ok:
        print(f"PASS: {label} valid ({summary})")
        for warn in warnings:
            print(f"  WARN: {warn}")
        return 0

    print(f"FAIL: {label} validation failed ({summary})")
    for err in errors:
        print(f"  - {err}")
    for warn in warnings:
        print(f"  WARN: {warn}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
