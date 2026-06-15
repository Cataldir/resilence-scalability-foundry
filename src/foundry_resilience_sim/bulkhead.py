"""Bulkhead isolation for deterministic endpoint concurrency."""

from __future__ import annotations

from collections import defaultdict

from foundry_resilience_sim.models import EndpointConfig


class Bulkhead:
    """Track in-flight work separately for each endpoint."""

    def __init__(self, endpoints: tuple[EndpointConfig, ...]) -> None:
        self._limits = {endpoint.name: endpoint.max_concurrent_requests for endpoint in endpoints}
        self._inflight_until: dict[str, list[int]] = defaultdict(list)

    def release_completed(self, tick: int) -> None:
        """Release completed in-flight work for all endpoints."""

        for endpoint_name, completion_ticks in list(self._inflight_until.items()):
            self._inflight_until[endpoint_name] = [
                completion_tick for completion_tick in completion_ticks if completion_tick > tick
            ]

    def try_acquire(self, endpoint_name: str, tick: int, duration_ticks: int) -> bool:
        """Reserve capacity for an endpoint if its bulkhead has room."""

        self.release_completed(tick)
        limit = self._limits[endpoint_name]
        in_flight = self._inflight_until[endpoint_name]
        if len(in_flight) >= limit:
            return False
        in_flight.append(tick + max(duration_ticks, 1))
        return True

    def current_inflight(self, tick: int) -> int:
        """Return total in-flight work at this tick."""

        self.release_completed(tick)
        return sum(len(items) for items in self._inflight_until.values())

    def max_inflight(self) -> int:
        """Return total configured concurrency across endpoints."""

        return sum(self._limits.values())

    def endpoint_inflight(self, endpoint_name: str, tick: int) -> int:
        """Return in-flight work for one endpoint."""

        self.release_completed(tick)
        return len(self._inflight_until[endpoint_name])
