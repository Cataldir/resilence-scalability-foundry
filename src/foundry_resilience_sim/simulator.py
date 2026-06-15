"""Deterministic local simulator for gateway resilience patterns."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import ceil
from pathlib import Path
from typing import Any

from foundry_resilience_sim.backpressure import BackpressureController
from foundry_resilience_sim.bulkhead import Bulkhead
from foundry_resilience_sim.circuit_breaker import CircuitBreaker
from foundry_resilience_sim.models import (
    EndpointConfig,
    FallbackRule,
    FailureReason,
    ScenarioConfig,
    WorkloadRequest,
)
from foundry_resilience_sim.routing import Router
from foundry_resilience_sim.telemetry import TelemetryWriter


@dataclass(frozen=True, slots=True)
class ExpandedRequest:
    """One concrete request expanded from a workload item."""

    sequence: int
    request: WorkloadRequest


@dataclass(frozen=True, slots=True)
class SimulationResult:
    """Summary returned after running a scenario."""

    scenario_name: str
    telemetry_path: Path
    events: tuple[dict[str, Any], ...]

    @property
    def counts(self) -> dict[str, int]:
        """Return event counts by event type."""

        return dict(Counter(str(event["event"]) for event in self.events))


def run_simulation(scenario: ScenarioConfig, telemetry_path: Path) -> SimulationResult:
    """Run a deterministic local simulation and write JSONL telemetry."""

    router = Router(scenario.routing_policy)
    circuit_breaker = CircuitBreaker(scenario.circuit_breaker)
    bulkhead = Bulkhead(router.endpoints)
    backpressure = BackpressureController(scenario.backpressure)
    events: list[dict[str, Any]] = []
    expanded_requests = _expand_requests(scenario)

    with TelemetryWriter(telemetry_path) as telemetry:
        for expanded in expanded_requests:
            request = expanded.request
            tick = request.arrival_tick
            bulkhead.release_completed(tick)
            event = {
                "event": "request_received",
                "scenario": scenario.name,
                "request": request.name,
                "sequence": expanded.sequence,
                "tick": tick,
                "capability": request.capability,
                "tokens": request.total_tokens,
            }
            _record(event, events, telemetry)
            _process_request(
                scenario=scenario,
                router=router,
                circuit_breaker=circuit_breaker,
                bulkhead=bulkhead,
                backpressure=backpressure,
                expanded=expanded,
                events=events,
                telemetry=telemetry,
            )
    return SimulationResult(scenario.name, telemetry_path, tuple(events))


def _process_request(
    *,
    scenario: ScenarioConfig,
    router: Router,
    circuit_breaker: CircuitBreaker,
    bulkhead: Bulkhead,
    backpressure: BackpressureController,
    expanded: ExpandedRequest,
    events: list[dict[str, Any]],
    telemetry: TelemetryWriter,
) -> None:
    request = expanded.request
    tick = request.arrival_tick
    attempted: set[str] = set()
    candidate_names: tuple[str, ...] | None = None
    attempt_number = 0
    max_attempts = max((rule.max_attempts for rule in scenario.fallback_policy.rules), default=1)

    while attempt_number < max_attempts:
        attempt_number += 1
        endpoint = router.choose(request, attempted, candidate_names)
        if endpoint is None:
            _record_rejection(
                events,
                telemetry,
                scenario.name,
                request,
                expanded.sequence,
                tick,
                "no_eligible_endpoint",
                None,
            )
            return
        attempted.add(endpoint.name)
        if not circuit_breaker.before_request(endpoint.name, tick):
            candidate_names = _fallback_candidates(
                scenario, router, endpoint, request, "circuit_open"
            )
            _record_attempt(events, telemetry, scenario.name, request, expanded, endpoint, "circuit_open")
            if candidate_names:
                _record_fallback(events, telemetry, scenario.name, request, expanded, endpoint, candidate_names)
                continue
            _record_rejection(events, telemetry, scenario.name, request, expanded.sequence, tick, "circuit_open", endpoint.name)
            return

        current_inflight = bulkhead.current_inflight(tick)
        decision = backpressure.evaluate(
            queue_depth=0,
            current_inflight=current_inflight,
            max_inflight=bulkhead.max_inflight(),
        )
        if not decision.allowed:
            candidate_names = _fallback_candidates(
                scenario, router, endpoint, request, "backpressure_rejected"
            )
            _record_attempt(
                events,
                telemetry,
                scenario.name,
                request,
                expanded,
                endpoint,
                "backpressure_rejected",
                {"utilization": round(decision.utilization, 4)},
            )
            if candidate_names:
                _record_fallback(events, telemetry, scenario.name, request, expanded, endpoint, candidate_names)
                continue
            _record_rejection(events, telemetry, scenario.name, request, expanded.sequence, tick, decision.reason, endpoint.name)
            return

        duration_ticks = ceil(endpoint.base_latency_ms / 1000)
        if not bulkhead.try_acquire(endpoint.name, tick, duration_ticks):
            candidate_names = _fallback_candidates(
                scenario, router, endpoint, request, "bulkhead_rejected"
            )
            _record_attempt(events, telemetry, scenario.name, request, expanded, endpoint, "bulkhead_rejected")
            if candidate_names:
                _record_fallback(events, telemetry, scenario.name, request, expanded, endpoint, candidate_names)
                continue
            _record_rejection(events, telemetry, scenario.name, request, expanded.sequence, tick, "bulkhead_rejected", endpoint.name)
            return

        if _should_fail(expanded, endpoint):
            circuit_breaker.record_failure(endpoint.name, tick)
            candidate_names = _fallback_candidates(
                scenario, router, endpoint, request, "simulated_failure"
            )
            _record_attempt(events, telemetry, scenario.name, request, expanded, endpoint, "simulated_failure")
            if candidate_names:
                _record_fallback(events, telemetry, scenario.name, request, expanded, endpoint, candidate_names)
                continue
            _record_rejection(events, telemetry, scenario.name, request, expanded.sequence, tick, "simulated_failure", endpoint.name)
            return

        circuit_breaker.record_success(endpoint.name)
        _record_attempt(events, telemetry, scenario.name, request, expanded, endpoint, "accepted")
        _record(
            {
                "event": "request_completed",
                "scenario": scenario.name,
                "request": request.name,
                "sequence": expanded.sequence,
                "tick": tick,
                "completion_tick": tick + duration_ticks,
                "endpoint": endpoint.name,
                "deployment_mode": endpoint.deployment_mode,
                "tokens": request.total_tokens,
            },
            events,
            telemetry,
        )
        return

    _record_rejection(
        events,
        telemetry,
        scenario.name,
        request,
        expanded.sequence,
        tick,
        "attempt_limit_reached",
        None,
    )


def _expand_requests(scenario: ScenarioConfig) -> list[ExpandedRequest]:
    expanded: list[ExpandedRequest] = []
    sequence = 0
    for request in scenario.workload.requests:
        for _ in range(request.count):
            expanded.append(ExpandedRequest(sequence=sequence, request=request))
            sequence += 1
    return sorted(expanded, key=lambda item: (item.request.arrival_tick, item.sequence))


def _fallback_candidates(
    scenario: ScenarioConfig,
    router: Router,
    source_endpoint: EndpointConfig,
    request: WorkloadRequest,
    reason: FailureReason,
) -> tuple[str, ...] | None:
    matching_rule = _find_rule(scenario.fallback_policy.rules, source_endpoint.name, reason)
    if matching_rule is None:
        if scenario.fallback_policy.default_action == "try_any_compatible":
            return tuple(
                endpoint.name
                for endpoint in router.endpoints
                if endpoint.name != source_endpoint.name and request.capability in endpoint.capabilities
            )
        return None
    required = set(matching_rule.required_capabilities or (request.capability,))
    candidates: list[str] = []
    for name in matching_rule.allowed_fallbacks:
        endpoint = router.endpoint_by_name(name)
        if endpoint is None or not endpoint.enabled:
            continue
        if required.issubset(set(endpoint.capabilities)) and request.capability in endpoint.capabilities:
            candidates.append(name)
    return tuple(candidates) or None


def _find_rule(
    rules: tuple[FallbackRule, ...], source: str, reason: FailureReason
) -> FallbackRule | None:
    for rule in rules:
        if rule.source == source and reason in rule.allowed_failure_reasons:
            return rule
    return None


def _should_fail(expanded: ExpandedRequest, endpoint: EndpointConfig) -> bool:
    request = expanded.request
    if endpoint.name in request.force_fail_endpoints:
        return True
    if endpoint.failure_rate <= 0.0:
        return False
    score_seed = expanded.sequence + sum(ord(char) for char in endpoint.name)
    score = (score_seed % 100) / 100.0
    return score < endpoint.failure_rate


def _record_attempt(
    events: list[dict[str, Any]],
    telemetry: TelemetryWriter,
    scenario_name: str,
    request: WorkloadRequest,
    expanded: ExpandedRequest,
    endpoint: EndpointConfig,
    outcome: str,
    extra: dict[str, Any] | None = None,
) -> None:
    event: dict[str, Any] = {
        "event": "route_attempt",
        "scenario": scenario_name,
        "request": request.name,
        "sequence": expanded.sequence,
        "tick": request.arrival_tick,
        "endpoint": endpoint.name,
        "deployment_mode": endpoint.deployment_mode,
        "outcome": outcome,
    }
    if extra:
        event.update(extra)
    _record(event, events, telemetry)


def _record_fallback(
    events: list[dict[str, Any]],
    telemetry: TelemetryWriter,
    scenario_name: str,
    request: WorkloadRequest,
    expanded: ExpandedRequest,
    source_endpoint: EndpointConfig,
    candidates: tuple[str, ...],
) -> None:
    _record(
        {
            "event": "fallback_selected",
            "scenario": scenario_name,
            "request": request.name,
            "sequence": expanded.sequence,
            "tick": request.arrival_tick,
            "source_endpoint": source_endpoint.name,
            "candidate_endpoints": list(candidates),
        },
        events,
        telemetry,
    )


def _record_rejection(
    events: list[dict[str, Any]],
    telemetry: TelemetryWriter,
    scenario_name: str,
    request: WorkloadRequest,
    sequence: int,
    tick: int,
    reason: str,
    endpoint_name: str | None,
) -> None:
    event: dict[str, Any] = {
        "event": "request_rejected",
        "scenario": scenario_name,
        "request": request.name,
        "sequence": sequence,
        "tick": tick,
        "reason": reason,
    }
    if endpoint_name is not None:
        event["endpoint"] = endpoint_name
    _record(event, events, telemetry)


def _record(
    event: dict[str, Any],
    events: list[dict[str, Any]],
    telemetry: TelemetryWriter,
) -> None:
    events.append(event)
    telemetry.write_event(event)
