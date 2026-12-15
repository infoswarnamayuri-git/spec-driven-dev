#!/usr/bin/env python3
"""Inspect spec-driven-dev artifacts in a repo and recommend the next stage/gate."""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

MILESTONE_HEADER_PATTERN = re.compile(r"\bM(\d+)\b", re.IGNORECASE)


def load_sibling_module(skill_name: str, module_name: str) -> ModuleType | None:
    """Dynamically import a validator script from a sibling skill directory."""
    script_path = Path(__file__).resolve().parents[2] / skill_name / "scripts" / f"{module_name}.py"
    if not script_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(f"spec_status_{module_name}", script_path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def extract_prd_milestones(prd_text: str) -> list[str]:
    """Extract ordered milestone IDs (M1, M2, ...) from PRD §11 or [M#] tags."""
    nums: set[int] = set()
    m11_match = re.search(
        r"^##\s+11\.\s+Milestones\b(.*?)(?=^##\s+\d+\.|\Z)",
        prd_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    if m11_match:
        for match in re.finditer(r"^\s*(?:\d+\.|[-*])\s+\*\*(M\d+)\b", m11_match.group(1), re.MULTILINE | re.IGNORECASE):
            nums.add(int(match.group(1)[1:]))
    for match in re.finditer(r"`?\[M(\d+)\]`?", prd_text, re.IGNORECASE):
        nums.add(int(match.group(1)))
    return [f"M{n}" for n in sorted(nums)]


def extract_meta(content: str, key: str) -> str | None:
    """Extract a `- **Key:** value` or `**Key:** value` field."""
    match = re.search(
        rf"^\s*(?:[-*]\s*)?\*\*{re.escape(key)}:\*\*\s*(.+?)\s*$",
        content,
        re.MULTILINE | re.IGNORECASE,
    )
    return match.group(1).strip() if match else None


def inspect_idea(root: Path) -> dict[str, Any]:
    """Inspect Stage 1 (docs/project-idea*.md)."""
    idea_path = find_latest_versioned(root / "docs", "project-idea")
    if idea_path is None:
        return {"status": "MISSING", "path": None, "gate": "MISSING", "errors": []}

    rel = idea_path.relative_to(root).as_posix()
    mod = load_sibling_module("grill-my-idea", "validate_project_idea")
    if mod is None:
        return {"status": "PRESENT", "path": rel, "gate": "UNKNOWN", "errors": []}

    is_valid, errors, gate = mod.validate_file(idea_path)
    return {
        "status": "VALID" if is_valid else "INVALID",
        "path": rel,
        "gate": gate,
        "errors": errors,
    }


def inspect_prd(root: Path) -> dict[str, Any]:
    """Inspect Stage 2 (docs/prd*.md)."""
    prd_path = find_latest_versioned(root / "docs", "prd")
    if prd_path is None:
        return {
            "status": "MISSING",
            "path": None,
            "gate": "MISSING",
            "milestones": [],
            "errors": [],
            "warnings": [],
        }

    rel = prd_path.relative_to(root).as_posix()
    text = prd_path.read_text(encoding="utf-8")
    milestones = extract_prd_milestones(text)
    mod = load_sibling_module("generate-prd", "validate_prd")
    if mod is None:
        return {
            "status": "PRESENT",
            "path": rel,
            "gate": "UNKNOWN",
            "milestones": milestones,
            "errors": [],
            "warnings": [],
        }

    is_valid, errors, warnings, gate = mod.validate_file(prd_path)
    return {
        "status": "VALID" if is_valid else "INVALID",
        "path": rel,
        "gate": gate,
        "milestones": milestones,
        "errors": errors,
        "warnings": warnings,
    }


def inspect_architecture(root: Path, ci_path: str | None) -> dict[str, Any]:
    """Inspect Stage 3 (AGENTS.md, docs/adr/, system-design.md, docs/standards/, CI)."""
    any_present = any(
        [
            (root / "AGENTS.md").exists(),
            (root / "docs" / "adr").is_dir(),
            (root / "docs" / "architecture" / "system-design.md").exists(),
            (root / "docs" / "standards").is_dir(),
        ]
    )
    if not any_present:
        return {"status": "MISSING", "errors": [], "ci_files": []}

    mod = load_sibling_module("architecture-and-standards", "validate_architecture")
    if mod is None:
        return {"status": "PRESENT", "errors": [], "ci_files": []}

    is_valid, errors, ci_files = mod.validate_architecture(root, ci_path)
    ci_rels = [
        p.relative_to(root).as_posix() if p.is_relative_to(root) else str(p)
        for p in ci_files
    ]
    return {
        "status": "VALID" if is_valid else "INVALID",
        "errors": errors,
        "ci_files": ci_rels,
    }


def inspect_milestones(root: Path, prd_info: dict[str, Any]) -> list[dict[str, Any]]:
    """Inspect Stage 4 (docs/milestones/m#-plan.md & m#-verification.md)."""
    milestones_dir = root / "docs" / "milestones"
    prd_path = (root / prd_info["path"]) if prd_info.get("path") else None
    mod = load_sibling_module("implement-milestone", "validate_milestone")

    discovered: dict[int, dict[str, Path]] = {}
    if milestones_dir.is_dir():
        for path in milestones_dir.glob("m*-plan.md"):
            m = re.match(r"^m(\d+)-plan\.md$", path.name, re.IGNORECASE)
            if m:
                discovered.setdefault(int(m.group(1)), {})["plan"] = path
        for path in milestones_dir.glob("m*-verification.md"):
            m = re.match(r"^m(\d+)-verification\.md$", path.name, re.IGNORECASE)
            if m:
                discovered.setdefault(int(m.group(1)), {})["report"] = path

    for mid in prd_info.get("milestones", []):
        num_m = MILESTONE_HEADER_PATTERN.match(mid)
        if num_m:
            discovered.setdefault(int(num_m.group(1)), {})

    results: list[dict[str, Any]] = []
    for num in sorted(discovered):
        mid = f"M{num}"
        files = discovered[num]
        plan_path = files.get("plan")
        report_path = files.get("report")

        entry: dict[str, Any] = {
            "milestone": mid,
            "plan_path": plan_path.relative_to(root).as_posix() if plan_path else None,
            "plan_status": None,
            "plan_valid": None,
            "plan_errors": [],
            "baseline": None,
            "report_path": report_path.relative_to(root).as_posix() if report_path else None,
            "gate_verdict": None,
            "report_valid": None,
            "report_errors": [],
        }

        if plan_path and plan_path.is_file():
            plan_text = plan_path.read_text(encoding="utf-8")
            entry["plan_status"] = extract_meta(plan_text, "Status")
            entry["baseline"] = extract_meta(plan_text, "Baseline")
            if mod is not None:
                p_ok, p_errs, _, _ = mod.validate_plan(plan_path, prd_path, mid)
                entry["plan_valid"] = p_ok
                entry["plan_errors"] = p_errs

        if report_path and report_path.is_file():
            report_text = report_path.read_text(encoding="utf-8")
            verdict_match = re.search(
                r"\*\*Gate Verdict:\*\*\s*`?([A-Z_]+)`?",
                report_text,
                re.IGNORECASE,
            )
            entry["gate_verdict"] = verdict_match.group(1).upper() if verdict_match else None
            if mod is not None and plan_path and plan_path.is_file():
                r_ok, r_errs, _, _ = mod.validate_verify(
                    plan_path, report_path, root, entry["baseline"], False
                )
                entry["report_valid"] = r_ok
                entry["report_errors"] = r_errs

        results.append(entry)

    return results


def recommend_next_step(
    idea: dict[str, Any],
    prd: dict[str, Any],
    arch: dict[str, Any],
    milestones: list[dict[str, Any]],
) -> dict[str, str]:
    """Determine the exact next gated command and explanation."""
    if idea["status"] == "MISSING":
        return {
            "next_command": "/grill-my-idea",
            "reason": "No docs/project-idea.md found. Start with the PM/BA discovery interview.",
        }
    if idea["status"] != "VALID" or idea["gate"] != "READY_FOR_PRD":
        return {
            "next_command": "/grill-my-idea",
            "reason": f"{idea['path']} is {idea['status']} ({idea['gate']}). Resolve validation errors or open questions before generating a PRD.",
        }

    if prd["status"] == "MISSING":
        return {
            "next_command": "/generate-prd",
            "reason": f"{idea['path']} is READY_FOR_PRD. Generate docs/prd.md next.",
        }
    if prd["status"] != "VALID" or prd["gate"] != "READY_FOR_ARCHITECTURE":
        return {
            "next_command": "/generate-prd",
            "reason": f"{prd['path']} is {prd['status']} ({prd['gate']}). Resolve PRD errors or §12 Gaps before architecture.",
        }

    if arch["status"] != "VALID":
        reason = (
            "No architecture artifacts found yet."
            if arch["status"] == "MISSING"
            else f"Architecture validation has {len(arch['errors'])} error(s)."
        )
        return {
            "next_command": "/architecture-and-standards",
            "reason": f"{prd['path']} is READY_FOR_ARCHITECTURE, and {reason}",
        }

    if not milestones:
        return {
            "next_command": "/implement-milestone M1",
            "reason": "Architecture & System Design are valid. Plan and implement Milestone 1.",
        }

    prev_completed: dict[str, Any] | None = None
    for ms in milestones:
        mid = ms["milestone"]
        if ms["plan_path"] is None:
            review_hint = (
                f" ({prev_completed['milestone']} passed verification — run /code-review {prev_completed['baseline']} if not yet reviewed)."
                if prev_completed and prev_completed.get("baseline")
                else ""
            )
            return {
                "next_command": f"/implement-milestone {mid}",
                "reason": f"{mid} has no milestone plan yet.{review_hint}",
            }
        if ms["plan_valid"] is False:
            return {
                "next_command": f"/implement-milestone {mid}",
                "reason": f"{ms['plan_path']} has validation errors to fix before execution.",
            }
        status_lower = (ms["plan_status"] or "").lower()
        if status_lower in {"draft", "approved", "in progress"}:
            return {
                "next_command": f"/implement-milestone {mid}",
                "reason": f"{mid} plan status is '{ms['plan_status']}'. Approve/execute {mid}.",
            }
        if ms["report_path"] is None or ms["gate_verdict"] != "READY_FOR_CODE_REVIEW" or ms["report_valid"] is False:
            return {
                "next_command": f"/implement-milestone {mid}",
                "reason": f"{mid} verification is missing, BLOCKED, or invalid ({ms['gate_verdict'] or 'no report'}).",
            }
        prev_completed = ms

    last_ms = milestones[-1]
    base_hint = f" {last_ms['baseline']}" if last_ms.get("baseline") else ""
    return {
        "next_command": f"/code-review{base_hint} (or evolve docs/prd.md -> v2)",
        "reason": f"All detected milestones ({milestones[0]['milestone']}..{last_ms['milestone']}) passed verification. Run code review or iterate on v2 requirements.",
    }


def collect_status(root: Path, ci_path: str | None = None) -> dict[str, Any]:
    """Inspect all 4 stages and compute the routing recommendation."""
    idea = inspect_idea(root)
    prd = inspect_prd(root)
    arch = inspect_architecture(root, ci_path)
    milestones = inspect_milestones(root, prd)
    recommendation = recommend_next_step(idea, prd, arch, milestones)
    return {
        "root": str(root),
        "stage_1_idea": idea,
        "stage_2_prd": prd,
        "stage_3_architecture": arch,
        "stage_4_milestones": milestones,
        "recommendation": recommendation,
    }


def print_human_report(report: dict[str, Any]) -> None:
    """Render a concise terminal summary of pipeline status and next gate."""
    s1 = report["stage_1_idea"]
    s2 = report["stage_2_prd"]
    s3 = report["stage_3_architecture"]
    ms_list = report["stage_4_milestones"]
    rec = report["recommendation"]

    print(f"Spec-Driven Status ({report['root']})")
    print("-" * 60)
    print(f"1. Idea         : {s1['status']} | Gate: {s1['gate']} | File: {s1['path'] or 'none'}")
    for err in s1["errors"]:
        print(f"   - ERROR: {err}")

    ms_summary = ", ".join(s2["milestones"]) if s2["milestones"] else "none"
    print(f"2. PRD          : {s2['status']} | Gate: {s2['gate']} | File: {s2['path'] or 'none'} | Milestones: {ms_summary}")
    for err in s2["errors"]:
        print(f"   - ERROR: {err}")

    ci_summary = ", ".join(s3["ci_files"]) if s3["ci_files"] else "none"
    print(f"3. Architecture : {s3['status']} | CI: {ci_summary}")
    for err in s3["errors"]:
        print(f"   - ERROR: {err}")

    if not ms_list:
        print("4. Milestones   : NONE")
    else:
        print("4. Milestones   :")
        for ms in ms_list:
            verdict = ms["gate_verdict"] or "NONE"
            p_state = ms["plan_status"] or "NO_PLAN"
            print(f"   - {ms['milestone']}: plan={p_state} | verdict={verdict} | baseline={ms['baseline'] or '-'}")
            for err in ms["plan_errors"] + ms["report_errors"]:
                print(f"     - ERROR: {err}")

    print("-" * 60)
    print(f"Next recommended: {rec['next_command']}")
    print(f"Why             : {rec['reason']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect spec-driven-dev status and recommend the next gate.")
    parser.add_argument("--root", default=".", help="Repository root directory (default: .)")
    parser.add_argument("--ci-path", default=None, help="Optional CI file/directory path passed to validate_architecture.py")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    args = parser.parse_args()

    report = collect_status(Path(args.root).resolve(), args.ci_path)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
