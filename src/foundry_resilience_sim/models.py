"""Typed configuration models for the local simulator."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

FailureReason = Literal[
    "circuit_open",
    "bulkhead_rejected",
    "backpressure_rejected",
    "simulated_failure",
    "capacity_guardrail",
]
RoutingStrategy = Literal["priority", "weighted_round_robin", "least_latency"]
DeploymentMode = Literal["managed", "self_hosted", "gateway"]


class StrictModel(BaseModel):
    """Base model that rejects unknown fields in public examples."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class EndpointConfig(StrictModel):
    """A synthetic model endpoint used by the simulator."""

    name: str = Field(min_length=1)
    model_family: str = Field(min_length=1)
    deployment_mode: DeploymentMode = "managed"
    region: str = Field(default="validate-target-region", min_length=1)
    priority: int = Field(default=1, ge=1)
    weight: int = Field(default=1, ge=0)
    enabled: bool = True
    max_concurrent_requests: int = Field(default=8, ge=1)
    estimated_requests_per_minute: int = Field(default=120, ge=1)
    estimated_tokens_per_minute: int = Field(default=120_000, ge=1)
    base_latency_ms: int = Field(default=900, ge=1)
    failure_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    capabilities: tuple[str, ...] = Field(default_factory=tuple)


class RoutingPolicy(StrictModel):
    """Routing policy evaluated by the local gateway simulation."""

    strategy: RoutingStrategy = "priority"
    endpoints: tuple[EndpointConfig, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def ensure_unique_endpoints(self) -> "RoutingPolicy":
        names = [endpoint.name for endpoint in self.endpoints]
        if len(names) != len(set(names)):
            raise ValueError("endpoint names must be unique")
        return self


class FallbackRule(StrictModel):
    """Allowed fallback path from one endpoint to other compatible endpoints."""

    source: str = Field(min_length=1)
    allowed_fallbacks: tuple[str, ...] = Field(default_factory=tuple)
    allowed_failure_reasons: tuple[FailureReason, ...] = Field(default_factory=tuple)
    required_capabilities: tuple[str, ...] = Field(default_factory=tuple)
    max_attempts: int = Field(default=2, ge=1)


class FallbackPolicy(StrictModel):
    """Fallback rules owned by the gateway layer."""

    default_action: Literal["reject", "try_any_compatible"] = "reject"
    rules: tuple[FallbackRule, ...] = Field(default_factory=tuple)


class CircuitBreakerSettings(StrictModel):
    """Circuit breaker thresholds measured in simulator ticks."""

    failure_threshold: int = Field(default=2, ge=1)
    recovery_ticks: int = Field(default=3, ge=1)
    half_open_successes: int = Field(default=1, ge=1)


class BackpressureSettings(StrictModel):
    """Queue and utilization guardrails for the simulated gateway."""

    max_queue_depth: int = Field(default=8, ge=0)
    reject_at_queue_depth: int = Field(default=8, ge=0)
    reject_at_utilization: float = Field(default=0.95, ge=0.0, le=1.0)


class WorkloadRequest(StrictModel):
    """A synthetic traffic unit used to build deterministic scenario runs."""

    name: str = Field(min_length=1)
    count: int = Field(default=1, ge=1)
    arrival_tick: int = Field(default=0, ge=0)
    prompt_tokens: int = Field(default=1_000, ge=1)
    completion_tokens: int = Field(default=500, ge=1)
    capability: str = Field(default="chat", min_length=1)
    force_fail_endpoints: tuple[str, ...] = Field(default_factory=tuple)

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class WorkloadProfile(StrictModel):
    """A named synthetic workload."""

    name: str = Field(min_length=1)
    requests: tuple[WorkloadRequest, ...] = Field(min_length=1)


class ScenarioConfig(StrictModel):
    """End-to-end simulation scenario."""

    name: str = Field(min_length=1)
    routing_policy: RoutingPolicy
    fallback_policy: FallbackPolicy = Field(default_factory=FallbackPolicy)
    circuit_breaker: CircuitBreakerSettings = Field(default_factory=CircuitBreakerSettings)
    backpressure: BackpressureSettings = Field(default_factory=BackpressureSettings)
    workload: WorkloadProfile


class TrafficClass(StrictModel):
    """Traffic shape used by the capacity estimator."""

    name: str = Field(min_length=1)
    requests_per_minute: int = Field(ge=1)
    average_prompt_tokens: int = Field(ge=1)
    average_completion_tokens: int = Field(ge=1)
    concurrency_multiplier: float = Field(default=1.0, ge=0.1)
    safety_margin: float = Field(default=0.25, ge=0.0, le=5.0)
    expected_latency_ms: int = Field(default=1_000, ge=1)


class CapacityEndpoint(StrictModel):
    """Synthetic capacity envelope for one endpoint."""

    name: str = Field(min_length=1)
    estimated_requests_per_minute: int = Field(ge=1)
    estimated_tokens_per_minute: int = Field(ge=1)
    max_concurrent_requests: int = Field(ge=1)


class WorkloadIntake(StrictModel):
    """Capacity planning intake for a public-safe report."""

    name: str = Field(min_length=1)
    traffic_classes: tuple[TrafficClass, ...] = Field(min_length=1)
    candidate_endpoints: tuple[CapacityEndpoint, ...] = Field(min_length=1)
    notes: tuple[str, ...] = Field(default_factory=tuple)
