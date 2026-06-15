from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_IMPORTS = {
    "http.client",
    "httpx",
    "requests",
    "socket",
    "urllib",
    "urllib.request",
}


def test_source_package_does_not_import_network_clients() -> None:
    imported: set[str] = set()
    for path in (ROOT / "src" / "foundry_resilience_sim").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)

    assert imported.isdisjoint(FORBIDDEN_IMPORTS)
