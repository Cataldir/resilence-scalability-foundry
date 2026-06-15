"""Capacity estimation for public-safe planning reports."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

from foundry_resilience_sim.models import TrafficClass, WorkloadIntake


@dataclass(frozen=True, slots=True)
class TrafficEstimate:
    """Computed demand for one traffic class."""

    name: str
    requests_per_minute: int
    tokens_per_minute: int
    required_concurrency: int


@dataclass(frozen=True, slots=True)
class CapacityEstimate:
    """Capacity estimate across traffic classes and candidate endpoints."""

    name: str
    traffic: tuple[TrafficEstimate, ...]
    required_requests_per_minute: int
    required_tokens_per_minute: int
    required_concurrency: int
    available_requests_per_minute: int
    available_tokens_per_minute: int
    available_concurrency: int
    enough_requests: bool
    enough_tokens: bool
    enough_concurrency: bool

    @property
    def enough_capacity(self) -> bool:
        """Return whether all simple capacity checks pass."""

        return self.enough_requests and self.enough_tokens and self.enough_concurrency


def estimate_traffic_class(traffic_class: TrafficClass) -> TrafficEstimate:
    """Estimate demand for one traffic class."""

    base_tokens = traffic_class.average_prompt_tokens + traffic_class.average_completion_tokens
    margin_multiplier = 1.0 + traffic_class.safety_margin
    tokens_per_minute = ceil(traffic_class.requests_per_minute * base_tokens * margin_multiplier)
    request_seconds = traffic_class.requests_per_minute / 60.0
    latency_seconds = traffic_class.expected_latency_ms / 1000.0
    required_concurrency = ceil(
        request_seconds
        * latency_seconds
        * traffic_class.concurrency_multiplier
        * margin_multiplier
    )
    return TrafficEstimate(
        name=traffic_class.name,
        requests_per_minute=ceil(traffic_class.requests_per_minute * margin_multiplier),
        tokens_per_minute=tokens_per_minute,
        required_concurrency=max(required_concurrency, 1),
    )


def estimate_capacity(intake: WorkloadIntake) -> CapacityEstimate:
    """Estimate whether candidate endpoints cover the synthetic workload."""

    traffic = tuple(estimate_traffic_class(item) for item in intake.traffic_classes)
    required_requests = sum(item.requests_per_minute for item in traffic)
    required_tokens = sum(item.tokens_per_minute for item in traffic)
    required_concurrency = sum(item.required_concurrency for item in traffic)
    available_requests = sum(item.estimated_requests_per_minute for item in intake.candidate_endpoints)
    available_tokens = sum(item.estimated_tokens_per_minute for item in intake.candidate_endpoints)
    available_concurrency = sum(item.max_concurrent_requests for item in intake.candidate_endpoints)
    return CapacityEstimate(
        name=intake.name,
        traffic=traffic,
        required_requests_per_minute=required_requests,
        required_tokens_per_minute=required_tokens,
        required_concurrency=required_concurrency,
        available_requests_per_minute=available_requests,
        available_tokens_per_minute=available_tokens,
        available_concurrency=available_concurrency,
        enough_requests=available_requests >= required_requests,
        enough_tokens=available_tokens >= required_tokens,
        enough_concurrency=available_concurrency >= required_concurrency,
    )


def render_capacity_report(intake: WorkloadIntake, estimate: CapacityEstimate) -> str:
    """Render a Markdown capacity report."""

    lines = [
        f"# Capacity Report: {estimate.name}",
        "",
        "This report is generated from synthetic planning inputs. Validate values in the target tenant, region, model, and deployment mode before production use.",
        "",
        "## Demand Summary",
        "",
        "| Traffic class | Requests/min | Tokens/min | Required concurrency |",
        "| --- | ---: | ---: | ---: |",
    ]
    for item in estimate.traffic:
        lines.append(
            f"| {item.name} | {item.requests_per_minute} | {item.tokens_per_minute} | {item.required_concurrency} |"
        )
    lines.extend(
        [
            "",
            "## Capacity Envelope",
            "",
            f"- Required requests/min: {estimate.required_requests_per_minute}",
            f"- Available requests/min: {estimate.available_requests_per_minute}",
            f"- Required tokens/min: {estimate.required_tokens_per_minute}",
            f"- Available tokens/min: {estimate.available_tokens_per_minute}",
            f"- Required concurrency: {estimate.required_concurrency}",
            f"- Available concurrency: {estimate.available_concurrency}",
            "",
            "## Decision",
            "",
            f"- Requests check: {'pass' if estimate.enough_requests else 'needs validation'}",
            f"- Token check: {'pass' if estimate.enough_tokens else 'needs validation'}",
            f"- Concurrency check: {'pass' if estimate.enough_concurrency else 'needs validation'}",
            f"- Overall: {'ready for proof test' if estimate.enough_capacity else 'revise plan before proof test'}",
            "",
            "## Notes",
            "",
        ]
    )
    for note in intake.notes:
        lines.append(f"- {note}")
    if not intake.notes:
        lines.append("- No notes supplied.")
    lines.append("")
    return "\n".join(lines)
