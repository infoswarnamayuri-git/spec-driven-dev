#!/usr/bin/env python3
"""Collect deterministic git diff, Write Allowlist, and spec context for /sdd-code-review."""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

MILESTONE_PLAN_RE = re.compile(r"^m(\d+)-plan\.md$", re.IGNORECASE)


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str] | None:
    """Run a git command safely, returning None if git is unavailable."""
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


def extract_meta(content: str, key: str) -> str | None:
    """Extract a `- **Key:** value` or `**Key:** value` metadata field."""
    match = re.search(
        rf"^\s*(?:[-*]\s*)?\*\*{re.escape(key)}:\*\*\s*(.+?)\s*$",
        content,
        re.MULTILINE | re.IGNORECASE,
    )
    if not match:
        return None
    return match.group(1).strip().strip("`")


def extract_h2_section(content: str, title_substring: str) -> str | None:
    """Extract the body of the first ## section whose title contains title_substring."""
    lines = content.splitlines()
    target = title_substring.lower()
    in_section = False
    collected: list[str] = []

    for line in lines:
        if line.startswith("## "):
            heading = re.sub(r"^#+\s*", "", line).strip().replace("`", "").lower()
            if in_section:
                break
            if target in heading:
                in_section = True
                continue
        elif in_section:
            collected.append(line)

    return "\n".join(collected) if in_section else None


def parse_write_allowlist(plan_content: str) -> list[str]:
    """Parse Create/Modify/Delete entries from '## 2. Write Allowlist'."""
    section = extract_h2_section(plan_content, "Write Allowlist")
    if section is None:
        return []

    entries: list[str] = []
    in_subsection = False
    for line in section.splitlines():
        stripped = line.strip()
        if stripped.startswith("### "):
            heading = stripped[4:].strip().lower()
            in_subsection = heading in {"create", "modify", "delete"}
            continue
        if in_subsection and stripped.startswith(("-", "*")):
            item = re.sub(r"^[-*]\s*", "", stripped).strip()
            if item.startswith("`") and "`" in item[1:]:
                item = item[1 : item.index("`", 1)]
            else:
                item = re.split(r"\s+[—–-]\s+|\s+\(", item, maxsplit=1)[0].strip()
            item = item.strip("`").strip()
            if item and item.lower() not in {"none", "none.", "n/a"}:
                entries.append(item.replace("\\", "/").lstrip("./"))
    return entries


def matches_allowlist(rel_path: str, allowlist: list[str]) -> bool:
    """Return True if rel_path matches any exact path, directory prefix, or glob."""
    norm = rel_path.replace("\\", "/").lstrip("./")
    for pattern in allowlist:
        pat = pattern.replace("\\", "/").lstrip("./")
        if not pat:
            continue
        if norm == pat or (pat.endswith("/") and norm.startswith(pat)) or fnmatch.fnmatch(norm, pat):
            return True
        if "**" in pat:
            regex_body = re.escape(pat)
            regex_body = regex_body.replace(r"\*\*/", "(?:.*/)?")
            regex_body = regex_body.replace(r"/\*\*", "(?:/.*)?")
            regex_body = regex_body.replace(r"\*\*", ".*")
            regex_body = regex_body.replace(r"\*", "[^/]*")
            if re.match(f"^{regex_body}$", norm):
                return True
    return False


def parse_porcelain_paths(output: str) -> list[str]:
    """Parse paths from `git status --porcelain -uall` output."""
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
    return sorted(set(paths))


def find_latest_versioned(docs_dir: Path, base_stem: str) -> Path | None:
    """Return latest docs/<base_stem>-vN.md or docs/<base_stem>.md if present."""
    if not docs_dir.is_dir():
        return None
    versioned: list[tuple[int, Path]] = []
    pattern = re.compile(rf"^{re.escape(base_stem)}-v(\d+)\.md$", re.IGNORECASE)
    for path in docs_dir.glob(f"{base_stem}-v*.md"):
        match = pattern.match(path.name)
        if match:
            versioned.append((int(match.group(1)), path))
    if versioned:
        versioned.sort(key=lambda item: item[0], reverse=True)
        return versioned[0][1]
    base_file = docs_dir / f"{base_stem}.md"
    return base_file if base_file.is_file() else None


def find_target_milestone(root: Path, requested_milestone: str | None) -> tuple[str | None, Path | None, Path | None]:
    """Locate the requested or most recent milestone plan & verification report."""
    milestones_dir = root / "docs" / "milestones"
    if not milestones_dir.is_dir():
        return requested_milestone.upper() if requested_milestone else None, None, None

    if requested_milestone:
        m = re.fullmatch(r"m?(\d+)", requested_milestone.strip(), re.IGNORECASE)
        if not m:
            return requested_milestone, None, None
        num = int(m.group(1))
        plan_path = milestones_dir / f"m{num}-plan.md"
        report_path = milestones_dir / f"m{num}-verification.md"
        return (
            f"M{num}",
            plan_path if plan_path.is_file() else None,
            report_path if report_path.is_file() else None,
        )

    candidates: list[tuple[int, Path]] = []
    for path in milestones_dir.glob("m*-plan.md"):
        match = MILESTONE_PLAN_RE.match(path.name)
        if match:
            candidates.append((int(match.group(1)), path))
    if not candidates:
        return None, None, None

    candidates.sort(key=lambda item: item[0], reverse=True)
    num, plan_path = candidates[0]
    report_path = milestones_dir / f"m{num}-verification.md"
    return f"M{num}", plan_path, report_path if report_path.is_file() else None


def collect_governing_docs(root: Path) -> dict[str, list[str]]:
    """Inventory spec and standards files in the repository."""
    docs_dir = root / "docs"
    prd_path = find_latest_versioned(docs_dir, "prd")
    standards: list[str] = []
    for candidate in (
        root / "AGENTS.md",
        root / "CONTRIBUTING.md",
        root / "CODING_STANDARDS.md",
    ):
        if candidate.is_file():
            standards.append(candidate.relative_to(root).as_posix())
    standards_dir = docs_dir / "standards"
    if standards_dir.is_dir():
        for path in sorted(standards_dir.glob("*.md")):
            standards.append(path.relative_to(root).as_posix())

    adrs: list[str] = []
    adr_dir = docs_dir / "adr"
    if adr_dir.is_dir():
        adrs = [p.relative_to(root).as_posix() for p in sorted(adr_dir.glob("*.md"))]

    specs: list[str] = []
    if prd_path is not None:
        specs.append(prd_path.relative_to(root).as_posix())
    sys_design = docs_dir / "architecture" / "system-design.md"
    if sys_design.is_file():
        specs.append(sys_design.relative_to(root).as_posix())

    return {"standards": standards, "adrs": adrs, "specs": specs}


def build_context(
    root: Path,
    cli_base: str | None,
    requested_milestone: str | None,
) -> tuple[int, dict[str, Any]]:
    """Gather git diff, allowlist, and spec/standards context. Returns (exit_code, payload)."""
    inside = run_git(root, ["rev-parse", "--is-inside-work-tree"])
    if inside is None or inside.returncode != 0 or inside.stdout.strip() != "true":
        return 1, {"error": f"Not a git repository: {root}"}

    milestone_id, plan_path, report_path = find_target_milestone(root, requested_milestone)
    plan_text = plan_path.read_text(encoding="utf-8") if plan_path else ""
    report_text = report_path.read_text(encoding="utf-8") if report_path else ""

    plan_status = extract_meta(plan_text, "Status") if plan_text else None
    plan_baseline = extract_meta(plan_text, "Baseline") if plan_text else None
    report_verdict = extract_meta(report_text, "Gate Verdict") if report_text else None
    allowlist = parse_write_allowlist(plan_text) if plan_text else []

    raw_base = cli_base or plan_baseline
    if not raw_base:
        return 1, {
            "error": "No baseline specified (--base) and no Baseline found in docs/milestones/m#-plan.md."
        }
    if raw_base == "NO_GIT":
        return 1, {"error": "Milestone plan Baseline is NO_GIT; git diff is unavailable."}

    head_res = run_git(root, ["rev-parse", "HEAD"])
    head_sha = head_res.stdout.strip() if head_res and head_res.returncode == 0 else None

    resolved_base: str | None = None
    diff_command: str | None = None
    committed_files: list[str] = []
    commits: list[str] = []
    diff_stat = ""

    if raw_base == "INITIAL_COMMIT":
        if head_sha:
            diff_command = "git show --stat --root HEAD"
            tree_res = run_git(
                root, ["-c", "core.quotepath=false", "diff-tree", "--no-commit-id", "--name-only", "-r", "--root", "HEAD"]
            )
            if tree_res and tree_res.returncode == 0:
                committed_files = sorted(
                    {ln.strip().replace("\\", "/").lstrip("./") for ln in tree_res.stdout.splitlines() if ln.strip()}
                )
            log_res = run_git(root, ["log", "--oneline", "HEAD"])
            if log_res and log_res.returncode == 0:
                commits = [ln.strip() for ln in log_res.stdout.splitlines() if ln.strip()]
            stat_res = run_git(root, ["diff-tree", "--stat", "--root", "HEAD"])
            if stat_res and stat_res.returncode == 0:
                diff_stat = stat_res.stdout.strip()
        resolved_base = "INITIAL_COMMIT"
    else:
        verify_res = run_git(root, ["rev-parse", "--verify", f"{raw_base}^{{commit}}"])
        if verify_res is None or verify_res.returncode != 0:
            return 1, {"error": f"Could not resolve baseline git ref '{raw_base}'."}
        resolved_base = verify_res.stdout.strip()
        diff_command = f"git diff {resolved_base}..HEAD"
        diff_res = run_git(root, ["-c", "core.quotepath=false", "diff", "--name-only", f"{resolved_base}..HEAD"])
        if diff_res and diff_res.returncode == 0:
            committed_files = sorted(
                {ln.strip().replace("\\", "/").lstrip("./") for ln in diff_res.stdout.splitlines() if ln.strip()}
            )
        log_res = run_git(root, ["log", "--oneline", f"{resolved_base}..HEAD"])
        if log_res and log_res.returncode == 0:
            commits = [ln.strip() for ln in log_res.stdout.splitlines() if ln.strip()]
        stat_res = run_git(root, ["diff", "--stat", f"{resolved_base}..HEAD"])
        if stat_res and stat_res.returncode == 0:
            diff_stat = stat_res.stdout.strip()

    status_res = run_git(root, ["-c", "core.quotepath=false", "status", "--porcelain", "-uall"])
    working_tree_files = (
        parse_porcelain_paths(status_res.stdout) if status_res and status_res.returncode == 0 else []
    )

    all_changed = sorted(set(committed_files) | set(working_tree_files))
    if not all_changed:
        return 2, {
            "error": f"Diff is empty between {raw_base} and HEAD (and working tree is clean).",
            "baseline": resolved_base,
            "head": head_sha,
        }

    implicit_allowed: set[str] = set()
    if plan_path is not None:
        implicit_allowed.add(plan_path.relative_to(root).as_posix())
    if report_path is not None:
        implicit_allowed.add(report_path.relative_to(root).as_posix())

    out_of_allowlist: list[str] = []
    if allowlist:
        out_of_allowlist = [
            f for f in all_changed if f not in implicit_allowed and not matches_allowlist(f, allowlist)
        ]

    docs = collect_governing_docs(root)
    payload: dict[str, Any] = {
        "root": str(root),
        "milestone": milestone_id,
        "plan_path": plan_path.relative_to(root).as_posix() if plan_path else None,
        "plan_status": plan_status,
        "verification_path": report_path.relative_to(root).as_posix() if report_path else None,
        "verification_gate": report_verdict,
        "baseline_input": raw_base,
        "baseline": resolved_base,
        "head": head_sha,
        "diff_command": diff_command,
        "commits": commits,
        "committed_files": committed_files,
        "working_tree_files": working_tree_files,
        "diff_stat": diff_stat,
        "allowlist_entries": allowlist,
        "out_of_allowlist": out_of_allowlist,
        "standards_files": docs["standards"],
        "adr_files": docs["adrs"],
        "spec_files": docs["specs"],
    }
    return 0, payload


def render_text(payload: dict[str, Any]) -> str:
    """Format review context payload as a concise terminal summary."""
    lines = [
        f"Code Review Context ({payload['root']})",
        "-" * 60,
        f"Milestone        : {payload['milestone'] or 'N/A'} (plan={payload['plan_status'] or 'none'}, verification={payload['verification_gate'] or 'none'})",
        f"Baseline -> Head : {payload['baseline']} -> {payload['head'] or 'HEAD'}",
        f"Diff command     : {payload['diff_command'] or 'working tree only'}",
        f"Commits ({len(payload['commits'])}): "
        + (", ".join(payload["commits"][:5]) if payload["commits"] else "none"),
        f"Committed files  : {len(payload['committed_files'])}",
        f"Working tree     : {len(payload['working_tree_files'])} uncommitted file(s)",
        f"Out-of-allowlist : {', '.join(payload['out_of_allowlist']) if payload['out_of_allowlist'] else ('none' if payload['allowlist_entries'] else 'N/A (no allowlist)')}",
        f"Standards files  : {', '.join(payload['standards_files']) if payload['standards_files'] else 'none'}",
        f"Spec files       : {', '.join(payload['spec_files']) if payload['spec_files'] else 'none'}",
        f"ADR files        : {len(payload['adr_files'])}",
        "-" * 60,
    ]
    if payload["diff_stat"]:
        lines.append("Diff stat:")
        lines.append(payload["diff_stat"])
    return "\n".join(lines)


def main() -> int:
    """CLI entrypoint for prepare_review.py."""
    parser = argparse.ArgumentParser(
        description="Assemble baseline, git diff, allowlist, and spec context for /sdd-code-review."
    )
    parser.add_argument("--root", default=".", help="Repository root directory (default: .)")
    parser.add_argument("--base", default=None, help="Override baseline commit SHA, branch, or tag")
    parser.add_argument("--milestone", default=None, help="Target milestone ID (e.g., M1)")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    exit_code, payload = build_context(root, args.base, args.milestone)

    if args.json:
        print(json.dumps(payload, indent=2))
    elif exit_code != 0:
        print(f"ERROR: {payload.get('error', 'Unknown error')}", file=sys.stderr)
    else:
        print(render_text(payload))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
