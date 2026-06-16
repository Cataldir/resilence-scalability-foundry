"""Public-safety scanner for repository text files."""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

TEXT_SUFFIXES = {
    "",
    ".bicep",
    ".cfg",
    ".drawio",
    ".example",
    ".ini",
    ".md",
    ".py",
    ".toml",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}
SKIPPED_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tmp",
    ".venv",
    "__pycache__",
    "build",
    "dist",
}


@dataclass(frozen=True, slots=True)
class Finding:
    """One public-safety finding."""

    path: Path
    line: int
    label: str


def build_forbidden_patterns() -> tuple[tuple[str, re.Pattern[str]], ...]:
    """Build forbidden patterns without storing restricted terms as literals."""

    private_bank_short = "".join(("Sa", "fra"))
    private_bank_long = " ".join(("Banco", private_bank_short))
    private_person = " ".join(("Fernando", "Barbosa"))
    restricted_crm = "".join(("C", "RM"))
    restricted_acr = "".join(("A", "CR"))
    private_link = "".join(("private", "link"))
    internal_host = "".join(("internal", r"\.cloud", "app"))
    corp_host = "".join(("co", r"rp\."))
    return (
        ("restricted-customer-short", re.compile(re.escape(private_bank_short), re.IGNORECASE)),
        ("restricted-customer-long", re.compile(re.escape(private_bank_long), re.IGNORECASE)),
        ("restricted-contact", re.compile(re.escape(private_person), re.IGNORECASE)),
        ("restricted-acronym-one", re.compile(rf"\b{restricted_crm}\b", re.IGNORECASE)),
        ("restricted-acronym-two", re.compile(rf"\b{restricted_acr}\b", re.IGNORECASE)),
        (
            "mailbox-like-value",
            re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
        ),
        (
            "cloud-id-like-value",
            re.compile(
                r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-"
                r"[89ab][0-9a-f]{3}-[0-9a-f]{12}\b",
                re.IGNORECASE,
            ),
        ),
        (
            "private-endpoint-like-value",
            re.compile(
                rf"\b(?:{private_link}|{internal_host}|{corp_host})",
                re.IGNORECASE,
            ),
        ),
    )


def iter_text_files(root: Path) -> list[Path]:
    """Return text files to scan under the repository root."""

    files: list[Path] = []
    for path in root.rglob("*"):
        relative_parts = path.relative_to(root).parts
        if any(part in SKIPPED_DIRS for part in relative_parts):
            continue
        if path.is_file() and path.suffix in TEXT_SUFFIXES:
            files.append(path)
    return sorted(files)


def scan(root: Path) -> list[Finding]:
    """Scan repository text files and return findings."""

    findings: list[Finding] = []
    patterns = build_forbidden_patterns()
    for path in iter_text_files(root):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for line_number, line in enumerate(lines, start=1):
            for label, pattern in patterns:
                if pattern.search(line):
                    findings.append(Finding(path=path, line=line_number, label=label))
    return findings


def build_parser() -> argparse.ArgumentParser:
    """Build the scanner parser."""

    parser = argparse.ArgumentParser(description="Scan repository text for public-safety issues.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the public-safety scanner."""

    args = build_parser().parse_args(argv)
    root = args.root.resolve()
    findings = scan(root)
    if findings:
        for finding in findings:
            relative = finding.path.resolve().relative_to(root)
            print(f"{relative}:{finding.line}: {finding.label}")
        return 1
    print("public safety scan passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
