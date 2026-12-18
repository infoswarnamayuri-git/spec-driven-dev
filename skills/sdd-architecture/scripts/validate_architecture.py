#!/usr/bin/env python3
"""Validate architecture artifacts: AGENTS.md, docs/adr/*, docs/architecture/system-design.md, docs/standards/*, and CI config."""

import argparse
import re
import sys
from pathlib import Path

REQUIRED_ADR_SECTIONS = [
    "status",
    "references",
    "context",
    "decision",
    "alternatives considered",
    "consequences",
]

REQUIRED_STANDARDS_FILES = [
    "testing.md",
    "coding.md",
    "security.md",
    "git.md",
]

REQUIRED_SYSTEM_DESIGN_SECTIONS = [
    "high-level architecture",
    "data model",
    "api",
    "key flows",
    "milestone scope",
]

PLACEHOLDER_PATTERNS = [
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"\[TODO[^\]]*\]", re.IGNORECASE),
    re.compile(r"\[command to [^\]]+\]", re.IGNORECASE),
    re.compile(r"\[Short Decision Title\]"),
    re.compile(r"#\s*ADR-NNNN\b"),
    re.compile(r"\[ADR-NNNN[^\]]*\]"),
    re.compile(r"\[FR-#,\s*NFR-#\]"),
    re.compile(r"\[Domain\]"),
    re.compile(r"\[Category Name\]"),
    re.compile(r"\[PREFIX-\d+\]"),
    re.compile(r"\[Short, specific rule title\]"),
    re.compile(r"\[Concrete, objectively verifiable[^\]]*\]"),
    re.compile(r"\[CI <job>[^\]]*\]"),
    re.compile(r"\[Option [AB]\]"),
    re.compile(r"\[Describe the architectural problem[^\]]*\]"),
    re.compile(r"\[State the chosen option clearly[^\]]*\]"),
    re.compile(r"\[Project Name\]"),
    re.compile(r"\[Client / UI\]"),
    re.compile(r"\[API / App Server\]"),
    re.compile(r"\[Primary Database\]"),
    re.compile(r"\[Component Name\]"),
    re.compile(r"\[Concrete responsibility and boundary\]"),
    re.compile(r"\[entity_name\]"),
    re.compile(r"\[e\.g\., POST /api/v1/items\]"),
    re.compile(r"\[Primary action\]"),
    re.compile(r"\[Core vertical slice components[^\]]*\]"),
]

CI_AUTO_DETECT_FILES = [
    ".gitlab-ci.yml",
    ".circleci/config.yml",
    "azure-pipelines.yml",
    "bitbucket-pipelines.yml",
    ".buildkite/pipeline.yml",
    ".buildkite/pipeline.yaml",
    "Jenkinsfile",
]

CI_GATE_PATTERNS: dict[str, re.Pattern[str]] = {
    "test": re.compile(
        r"\b(pytest|vitest|jest|mocha|ava|unittest|rspec|phpunit|go\s+test|cargo\s+test|"
        r"npm\s+test|pnpm\s+test|yarn\s+test|bun\s+test|mvn\s+test|gradle\w*\s+test|"
        r"dotnet\s+test|test)\b",
        re.IGNORECASE,
    ),
    "coverage": re.compile(
        r"(--cov\b|\bcoverage\b|\bdiff-cover\b|\bcoverprofile\b|\bc8\b|\bnyc\b|"
        r"\bistanbul\b|\blcov\b|\btarpaulin\b|\bjacoco\b|\bcodecov\b|\bcoveralls\b)",
        re.IGNORECASE,
    ),
    "lint": re.compile(
        r"\b(eslint|ruff|flake8|pylint|golangci-lint|clippy|rubocop|biome|oxlint|"
        r"prettier|checkstyle|spotless|shellcheck|hadolint|lint)\b",
        re.IGNORECASE,
    ),
    "type-check": re.compile(
        r"\b(tsc|mypy|pyright|basedpyright|typecheck|type-check|type_check|"
        r"go\s+vet|cargo\s+check|sorbet|flow)\b",
        re.IGNORECASE,
    ),
    "dependency-scan": re.compile(
        r"\b(npm\s+audit|pnpm\s+audit|yarn\s+audit|pip-audit|safety|cargo\s+audit|"
        r"govulncheck|snyk|trivy|grype|osv-scanner|dependency-check|dependency-review|"
        r"dependabot|bundler-audit|composer\s+audit)\b",
        re.IGNORECASE,
    ),
    "SAST": re.compile(
        r"\b(sast|semgrep|codeql|bandit|gosec|brakeman|sonarqube|sonar-scanner|"
        r"bearer|horusec|checkmarx|veracode|fortify)\b",
        re.IGNORECASE,
    ),
}

TRACE_TAG_PATTERN = re.compile(r"\b(?:ADR-\d{4}|NFR-\d+)\b")
FR_LINK_PATTERN = re.compile(r"\bFR-(?:#|\d+)")
ADR_FILENAME_PATTERN = re.compile(r"^(\d{4})-(.+)\.md$")


def check_placeholders(content: str, label: str, errors: list[str]) -> None:
    """Append an error if any unreplaced template placeholder is present."""
    for pattern in PLACEHOLDER_PATTERNS:
        if pattern.search(content):
            errors.append(f"{label}: unreplaced template placeholder matching {pattern.pattern}")


def validate_agents_md(root: Path, errors: list[str]) -> None:
    """Validate AGENTS.md existence, <100 line limit, placeholders, and required links."""
    agents_path = root / "AGENTS.md"
    if not agents_path.exists():
        errors.append(f"Missing required file: {agents_path}")
        return

    content = agents_path.read_text(encoding="utf-8")
    if not content.strip():
        errors.append("AGENTS.md is empty")
        return

    lines = content.splitlines()
    if len(lines) >= 100:
        errors.append(f"AGENTS.md must be strictly < 100 lines (found {len(lines)} lines)")

    check_placeholders(content, "AGENTS.md", errors)

    if not re.search(r"docs/prd(?:-v\d+)?\.md", content):
        errors.append("AGENTS.md missing reference/link to 'docs/prd.md' (or 'docs/prd-vN.md')")

    for required_link in (
        "docs/adr/",
        "docs/architecture/system-design.md",
        "docs/standards/",
    ):
        if required_link not in content:
            errors.append(f"AGENTS.md missing reference/link to '{required_link}'")


def validate_adrs(root: Path, errors: list[str]) -> None:
    """Validate docs/adr/NNNN-*.md sequential numbering, sections, and placeholders."""
    adr_dir = root / "docs" / "adr"
    if not adr_dir.is_dir():
        errors.append(f"Missing required directory: {adr_dir}")
        return

    md_files = sorted(adr_dir.glob("*.md"))
    adr_entries: list[tuple[int, Path]] = []

    for path in md_files:
        if path.name.lower() == "readme.md":
            continue
        match = ADR_FILENAME_PATTERN.match(path.name)
        if not match:
            errors.append(f"ADR filename must match NNNN-title.md: {path.name}")
            continue
        adr_entries.append((int(match.group(1)), path))

    if not adr_entries:
        errors.append("docs/adr/ must contain at least one NNNN-title.md file")
        return

    adr_entries.sort(key=lambda item: item[0])

    # Check sequential numbering starting at 0001 without duplicates or gaps.
    seen_numbers: set[int] = set()
    for num, path in adr_entries:
        if num in seen_numbers:
            errors.append(f"Duplicate ADR number {num:04d}: {path.name}")
        seen_numbers.add(num)

    expected = 1
    for num in sorted(seen_numbers):
        if num != expected:
            errors.append(f"ADR numbering gap/mismatch: expected {expected:04d}, found {num:04d}")
            expected = num
        expected += 1

    # Check content and required sections of each ADR.
    for _, path in adr_entries:
        content = path.read_text(encoding="utf-8")
        if not content.strip():
            errors.append(f"ADR file is empty: {path.name}")
            continue

        check_placeholders(content, f"docs/adr/{path.name}", errors)

        headings = {
            re.sub(r"^#+\s*", "", line).strip().lower()
            for line in content.splitlines()
            if line.startswith("## ")
        }
        for section in REQUIRED_ADR_SECTIONS:
            if section not in headings:
                errors.append(f"docs/adr/{path.name}: missing required section '## {section.title()}'")


def validate_standards(root: Path, errors: list[str]) -> None:
    """Validate all 4 docs/standards/*.md files, rule trace tags, and testing FR linkage."""
    standards_dir = root / "docs" / "standards"
    if not standards_dir.is_dir():
        errors.append(f"Missing required directory: {standards_dir}")
        return

    for filename in REQUIRED_STANDARDS_FILES:
        path = standards_dir / filename
        label = f"docs/standards/{filename}"
        if not path.exists():
            errors.append(f"Missing required standards file: {label}")
            continue

        content = path.read_text(encoding="utf-8")
        if not content.strip():
            errors.append(f"Standards file is empty: {label}")
            continue

        check_placeholders(content, label, errors)

        # Parse ### rule blocks and verify each has ADR-NNNN or NFR-# trace tag.
        lines = content.splitlines()
        rule_blocks: list[tuple[str, str]] = []
        current_title: str | None = None
        current_body: list[str] = []

        for line in lines:
            if line.startswith("### "):
                if current_title is not None:
                    rule_blocks.append((current_title, "\n".join(current_body)))
                current_title = line[4:].strip()
                current_body = []
            elif line.startswith("## ") and current_title is not None:
                rule_blocks.append((current_title, "\n".join(current_body)))
                current_title = None
                current_body = []
            elif current_title is not None:
                current_body.append(line)

        if current_title is not None:
            rule_blocks.append((current_title, "\n".join(current_body)))

        if not rule_blocks:
            errors.append(f"{label}: no rule entries found (expected '### [PREFIX-NN] ...' headings)")
            continue

        for title, body in rule_blocks:
            if not TRACE_TAG_PATTERN.search(body):
                errors.append(
                    f"{label}: rule '{title}' missing ADR-NNNN or NFR-# trace tag"
                )

        if filename == "testing.md" and not FR_LINK_PATTERN.search(content):
            errors.append("docs/standards/testing.md: must require FR-# linkage in tests")


def validate_system_design(root: Path, errors: list[str]) -> None:
    """Validate docs/architecture/system-design.md sections, Mermaid diagram, placeholders, and traces."""
    design_path = root / "docs" / "architecture" / "system-design.md"
    label = "docs/architecture/system-design.md"
    if not design_path.exists():
        errors.append(f"Missing required file: {design_path}")
        return

    content = design_path.read_text(encoding="utf-8")
    if not content.strip():
        errors.append(f"{label} is empty")
        return

    check_placeholders(content, label, errors)

    headings = [
        re.sub(r"^#+\s*", "", line).strip().lower()
        for line in content.splitlines()
        if line.startswith("## ")
    ]
    for section in REQUIRED_SYSTEM_DESIGN_SECTIONS:
        if not any(section in heading for heading in headings):
            errors.append(f"{label}: missing required section matching '## ... {section} ...'")

    if "```mermaid" not in content.lower():
        errors.append(f"{label}: must include at least one Mermaid diagram (```mermaid)")

    if not TRACE_TAG_PATTERN.search(content) and not FR_LINK_PATTERN.search(content):
        errors.append(f"{label}: must trace components/contracts to ADR-NNNN, FR-#, or NFR-# IDs")


def find_ci_files(root: Path, ci_path_arg: str | None) -> list[Path]:
    """Locate CI configuration files from --ci-path or common CI conventions."""
    if ci_path_arg:
        candidate = Path(ci_path_arg)
        if not candidate.is_absolute():
            candidate = root / candidate
        if candidate.is_dir():
            found = sorted(list(candidate.glob("*.yml")) + list(candidate.glob("*.yaml")))
            jenkinsfile = candidate / "Jenkinsfile"
            if jenkinsfile.is_file():
                found.append(jenkinsfile)
            return found
        return [candidate] if candidate.exists() else []

    detected: list[Path] = []
    gh_dir = root / ".github" / "workflows"
    if gh_dir.is_dir():
        detected.extend(sorted(gh_dir.glob("*.yml")))
        detected.extend(sorted(gh_dir.glob("*.yaml")))

    for rel in CI_AUTO_DETECT_FILES:
        path = root / rel
        if path.is_file():
            detected.append(path)

    return detected


def strip_ci_comments(text: str, path: Path) -> str:
    """Strip comments from CI config text so commented-out tool names don't pass gates."""
    if path.name == "Jenkinsfile" or path.suffix.lower() in {".groovy", ".jenkinsfile"}:
        no_block = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
        return "\n".join(re.sub(r"(?:^|\s)//.*$", "", line) for line in no_block.splitlines())
    return "\n".join(re.sub(r"(?:^|\s)#.*$", "", line) for line in text.splitlines())


def validate_ci(root: Path, ci_path_arg: str | None, errors: list[str]) -> list[Path]:
    """Validate CI configuration exists and covers all 6 required quality gates."""
    ci_files = find_ci_files(root, ci_path_arg)
    if not ci_files:
        hint = f"--ci-path '{ci_path_arg}'" if ci_path_arg else "auto-detection (.github/workflows/*.yml, .gitlab-ci.yml, .circleci/config.yml, etc.)"
        errors.append(f"No CI configuration file found via {hint}")
        return []

    combined_parts: list[str] = []
    for path in ci_files:
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            errors.append(f"CI configuration file is empty: {path}")
        combined_parts.append(strip_ci_comments(text, path))

    combined = "\n".join(combined_parts)
    if not combined.strip():
        return ci_files

    for gate_name, pattern in CI_GATE_PATTERNS.items():
        if not pattern.search(combined):
            errors.append(f"CI configuration missing required gate: {gate_name}")

    return ci_files


def validate_architecture(root: Path, ci_path_arg: str | None = None) -> tuple[bool, list[str], list[Path]]:
    """Run all architecture & standards validation checks."""
    errors: list[str] = []
    validate_agents_md(root, errors)
    validate_adrs(root, errors)
    validate_system_design(root, errors)
    validate_standards(root, errors)
    ci_files = validate_ci(root, ci_path_arg, errors)
    return len(errors) == 0, errors, ci_files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate AGENTS.md, docs/adr/, docs/standards/, and CI configuration."
    )
    parser.add_argument("--root", default=".", help="Repository root directory (default: .)")
    parser.add_argument(
        "--ci-path",
        default=None,
        help="Optional explicit path to CI file or directory (overrides auto-detection).",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    is_valid, errors, ci_files = validate_architecture(root, args.ci_path)

    if is_valid:
        ci_list = ", ".join(str(p.relative_to(root)) if p.is_relative_to(root) else str(p) for p in ci_files)
        print(f"PASS: Architecture & standards valid (CI: {ci_list})")
        return 0

    print("FAIL: Architecture & standards validation failed")
    for err in errors:
        print(f"  - {err}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
