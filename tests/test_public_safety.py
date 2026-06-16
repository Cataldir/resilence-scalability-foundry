from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from tools.validate_public_safety import scan

ROOT = Path(__file__).resolve().parents[1]


def test_public_safety_scan_passes_for_repository() -> None:
    result = subprocess.run(
        [sys.executable, "tools/validate_public_safety.py", "--root", "."],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr


def test_public_safety_scan_detects_private_customer_token(tmp_path: Path) -> None:
    restricted = "".join(("Sa", "fra"))
    sample = tmp_path / "sample.md"
    sample.write_text(restricted, encoding="utf-8")

    findings = scan(tmp_path)

    assert findings
    assert findings[0].label == "restricted-customer-short"


def test_public_safety_scan_detects_private_token_in_drawio(tmp_path: Path) -> None:
    restricted = "".join(("Sa", "fra"))
    sample = tmp_path / "architecture.drawio"
    sample.write_text(f"<mxfile><diagram>{restricted}</diagram></mxfile>", encoding="utf-8")

    findings = scan(tmp_path)

    assert findings
    assert findings[0].path == sample
    assert findings[0].label == "restricted-customer-short"
