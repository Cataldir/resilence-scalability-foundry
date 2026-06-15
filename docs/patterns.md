# Resilience Patterns

## Gateway-Owned Routing

Routing belongs at the gateway boundary. Application code should call a stable gateway contract while platform owners manage endpoint order, fallback eligibility, throttling, and observability.

## Explicit Fallback

Fallback should be approved per source endpoint, failure reason, and required capability. A fallback path that changes quality, latency, data handling, or cost needs product and platform review.

## Circuit Breaker

A circuit breaker protects the system from repeatedly calling a failing endpoint. The simulator uses closed, open, and half-open states with deterministic recovery ticks.

## Bulkhead Isolation

Bulkheads cap concurrent work per endpoint. They keep one target or workload class from exhausting the shared gateway path.

## Backpressure

Backpressure rejects work when queue or utilization guardrails are exceeded. Rejection is an intentional protective behavior and should be visible in telemetry.

## Telemetry

Every route attempt should record request identity, capability, endpoint, deployment mode, outcome, token count, and fallback decisions. The local simulator emits these records as JSONL.
