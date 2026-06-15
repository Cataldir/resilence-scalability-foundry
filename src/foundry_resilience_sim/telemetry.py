"""JSONL telemetry helpers for simulator output."""

from __future__ import annotations

import json
from pathlib import Path
from types import TracebackType
from typing import Any


class TelemetryWriter:
    """Write deterministic JSONL events to a local file."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._handle = None

    def __enter__(self) -> "TelemetryWriter":
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self._path.open("w", encoding="utf-8", newline="\n")
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._handle is not None:
            self._handle.close()

    def write_event(self, event: dict[str, Any]) -> None:
        """Write one telemetry event as sorted ASCII JSON."""

        if self._handle is None:
            raise RuntimeError("telemetry writer is not open")
        self._handle.write(
            json.dumps(event, ensure_ascii=True, allow_nan=False, sort_keys=True) + "\n"
        )


def read_events(path: Path) -> list[dict[str, Any]]:
    """Read JSONL telemetry from disk."""

    events: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                events.append(json.loads(line))
    return events
