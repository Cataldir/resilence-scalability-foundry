# Resilience Patterns

The architecture uses established reliability and integration patterns, but
keeps them intentionally small. The goal is reviewable behavior: gateway policy
decides where a request can go, resilience controls prevent cascading failure,
and telemetry proves what happened.

## Pattern Map

| Pattern | Source catalog | Use in this reference | Guarantee | Trade-off |
| --- | --- | --- | --- | --- |
| API Gateway | microservices.io API Gateway pattern | One stable inference contract owns routing, fallback, overload behavior, and telemetry. | Applications do not embed endpoint order or fallback ladders. | The gateway becomes a critical control point and must be operated carefully. |
| Circuit Breaker | microservices.io Circuit Breaker pattern | Stop repeated calls to unhealthy managed or self-hosted endpoints. | Failing dependencies do not consume unbounded gateway resources. | Thresholds need target-environment tuning to avoid false positives. |
| Bulkhead | Reliability isolation pattern | Limit concurrent work per endpoint or workload class. | One path cannot consume all gateway capacity. | Underused isolated capacity may not be automatically shared. |
| Backpressure | Reliability self-preservation pattern | Reject or defer work when queue or utilization guardrails are exceeded. | Overload is bounded and visible instead of hidden. | Callers must handle controlled rejection. |
| Observable Degradation | Azure Well-Architected reliability and operations guidance | Mark fallback, rejection, circuit state, and recovery in telemetry. | Reviewers can distinguish normal service from degraded service. | Telemetry schema discipline is required. |
| Evidence Before Scaling | ADR-0003 and Azure Well-Architected reliability guidance | Require measured demand and proof-of-capacity tests before scale recommendations. | Public examples are not confused with capacity commitments. | Teams must invest in measurement before making confident claims. |

## Gateway-Owned Routing

Routing belongs at the gateway boundary. Application code should call a stable gateway contract while platform owners manage endpoint order, fallback eligibility, throttling, and observability.

Invariant: no application route should hard-code managed, regional, or open-model
endpoint order. A route that bypasses the gateway bypasses the architecture.

## Explicit Fallback

Fallback should be approved per source endpoint, failure reason, and required capability. A fallback path that changes quality, latency, data handling, or cost needs product and platform review.

Invariant: fallback fails closed. If the matrix does not approve a source,
target, capability, failure reason, and attempt budget, the gateway returns a
controlled rejection instead of guessing.

## Circuit Breaker

A circuit breaker protects the system from repeatedly calling a failing endpoint. The simulator uses closed, open, and half-open states with deterministic recovery ticks.

Invariant: an open circuit is a reliability decision, not an outage by itself.
It prevents a known failing path from cascading while fallback or controlled
rejection takes over.

## Bulkhead Isolation

Bulkheads cap concurrent work per endpoint. They keep one target or workload class from exhausting the shared gateway path.

Invariant: batch, fallback, and interactive work should have separately reviewed
capacity envelopes when they have different business impact or latency
expectations.

## Backpressure

Backpressure rejects work when queue or utilization guardrails are exceeded. Rejection is an intentional protective behavior and should be visible in telemetry.

Invariant: silent queue growth is not allowed. The gateway must either admit,
defer through an explicit contract, or reject with a visible reason.

## Telemetry

Every route attempt should record request identity, capability, endpoint, deployment mode, outcome, token count, and fallback decisions. The local simulator emits these records as JSONL.

Invariant: every degraded path needs enough telemetry to answer four questions:
what was requested, which route was attempted, why fallback or rejection happened,
and what recovery state was observed.

## Evidence Before Scaling

Capacity decisions require measured request rate, token distribution, latency,
retry, fallback, rejection, and deployment-mode throughput from the target
environment. Synthetic examples are useful for shaping the test, not for making
quota or availability commitments.

Invariant: every scale recommendation must identify whether its input is
synthetic, measured in a private test, or observed in production.

## Observable Degradation

Degraded service is acceptable only when it is deliberate, policy-approved, and
visible. Regional fallback, open-model fallback, and controlled rejection should
produce distinct telemetry markers so architecture reviewers can reason about
customer experience, cost, quality, and recovery.

Invariant: if a reviewer cannot tell the difference between primary service,
regional fallback, open-model fallback, and rejection, the architecture is not
observable enough.
