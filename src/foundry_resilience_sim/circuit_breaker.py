"""Circuit breaker state machine for local simulation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from foundry_resilience_sim.models import CircuitBreakerSettings

BreakerStateName = Literal["closed", "open", "half_open"]


@dataclass(slots=True)
class CircuitState:
    """Mutable circuit state for one endpoint."""

    state: BreakerStateName = "closed"
    failure_count: int = 0
    success_count: int = 0
    opened_at_tick: int | None = None


class CircuitBreaker:
    """Track endpoint health and gate requests after repeated failures."""

    def __init__(self, settings: CircuitBreakerSettings) -> None:
        self._settings = settings
        self._states: dict[str, CircuitState] = {}

    def state_for(self, endpoint_name: str) -> CircuitState:
        """Return mutable state for an endpoint."""

        return self._states.setdefault(endpoint_name, CircuitState())

    def before_request(self, endpoint_name: str, tick: int) -> bool:
        """Return whether a request may attempt the endpoint at this tick."""

        state = self.state_for(endpoint_name)
        if state.state != "open":
            return True
        opened_at = state.opened_at_tick or 0
        if tick - opened_at >= self._settings.recovery_ticks:
            state.state = "half_open"
            state.success_count = 0
            return True
        return False

    def record_success(self, endpoint_name: str) -> None:
        """Record a successful endpoint attempt."""

        state = self.state_for(endpoint_name)
        if state.state == "half_open":
            state.success_count += 1
            if state.success_count >= self._settings.half_open_successes:
                state.state = "closed"
                state.failure_count = 0
                state.success_count = 0
                state.opened_at_tick = None
            return
        state.failure_count = 0
        state.success_count = 0

    def record_failure(self, endpoint_name: str, tick: int) -> None:
        """Record a failed endpoint attempt and open the circuit if needed."""

        state = self.state_for(endpoint_name)
        if state.state == "half_open":
            self._open(state, tick)
            return
        state.failure_count += 1
        if state.failure_count >= self._settings.failure_threshold:
            self._open(state, tick)

    def _open(self, state: CircuitState, tick: int) -> None:
        state.state = "open"
        state.opened_at_tick = tick
        state.success_count = 0
