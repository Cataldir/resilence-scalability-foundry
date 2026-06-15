"""Gateway routing strategies for synthetic endpoints."""

from __future__ import annotations

from collections import defaultdict

from foundry_resilience_sim.models import EndpointConfig, RoutingPolicy, WorkloadRequest


class Router:
    """Select endpoints using the routing strategy configured for the gateway."""

    def __init__(self, policy: RoutingPolicy) -> None:
        self._policy = policy
        self._weighted_cursor: dict[str, int] = defaultdict(int)

    @property
    def endpoints(self) -> tuple[EndpointConfig, ...]:
        """Return configured endpoints in policy order."""

        return self._policy.endpoints

    def endpoint_by_name(self, name: str) -> EndpointConfig | None:
        """Return a configured endpoint by name."""

        for endpoint in self._policy.endpoints:
            if endpoint.name == name:
                return endpoint
        return None

    def choose(
        self,
        request: WorkloadRequest,
        blocked_endpoints: set[str] | None = None,
        candidates: tuple[str, ...] | None = None,
    ) -> EndpointConfig | None:
        """Choose an endpoint for a workload request."""

        blocked = blocked_endpoints or set()
        eligible = self._eligible_endpoints(request, blocked, candidates)
        if not eligible:
            return None
        if self._policy.strategy == "least_latency":
            return min(eligible, key=lambda item: (item.base_latency_ms, item.priority, item.name))
        if self._policy.strategy == "weighted_round_robin":
            return self._choose_weighted(request.capability, eligible)
        return min(eligible, key=lambda item: (item.priority, -item.weight, item.name))

    def _eligible_endpoints(
        self,
        request: WorkloadRequest,
        blocked: set[str],
        candidates: tuple[str, ...] | None,
    ) -> list[EndpointConfig]:
        candidate_set = set(candidates) if candidates is not None else None
        return [
            endpoint
            for endpoint in self._policy.endpoints
            if endpoint.enabled
            and endpoint.name not in blocked
            and (candidate_set is None or endpoint.name in candidate_set)
            and request.capability in endpoint.capabilities
        ]

    def _choose_weighted(self, capability: str, endpoints: list[EndpointConfig]) -> EndpointConfig:
        weighted = [endpoint for endpoint in endpoints if endpoint.weight > 0]
        if not weighted:
            return min(endpoints, key=lambda item: (item.priority, item.name))
        ordered = sorted(weighted, key=lambda item: (item.priority, item.name))
        total_weight = sum(endpoint.weight for endpoint in ordered)
        cursor = self._weighted_cursor[capability] % total_weight
        self._weighted_cursor[capability] += 1
        cumulative = 0
        for endpoint in ordered:
            cumulative += endpoint.weight
            if cursor < cumulative:
                return endpoint
        return ordered[-1]
