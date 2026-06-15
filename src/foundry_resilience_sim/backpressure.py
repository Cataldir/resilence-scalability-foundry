"""Backpressure decisions for local gateway simulation."""

from __future__ import annotations

from dataclasses import dataclass

from foundry_resilience_sim.models import BackpressureSettings


@dataclass(frozen=True, slots=True)
class BackpressureDecision:
    """Decision returned by the backpressure controller."""

    allowed: bool
    reason: str
    utilization: float


class BackpressureController:
    """Reject work when queue depth or utilization crosses configured guardrails."""

    def __init__(self, settings: BackpressureSettings) -> None:
        self._settings = settings

    def evaluate(
        self,
        *,
        queue_depth: int,
        current_inflight: int,
        max_inflight: int,
    ) -> BackpressureDecision:
        """Return the backpressure decision for the current gateway state."""

        utilization = 0.0 if max_inflight == 0 else current_inflight / max_inflight
        if queue_depth >= self._settings.reject_at_queue_depth:
            return BackpressureDecision(False, "queue_depth", utilization)
        if utilization >= self._settings.reject_at_utilization:
            return BackpressureDecision(False, "utilization", utilization)
        return BackpressureDecision(True, "accepted", utilization)
