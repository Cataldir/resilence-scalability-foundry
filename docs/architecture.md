# Architecture

This repository models a public-safe resilience planning flow for Azure AI Foundry and self-hosted open model deployments. It is a local simulator, not a deployment guide.

## Logical Components

| Component | Responsibility |
| --- | --- |
| Gateway router | Chooses an endpoint from a routing policy. |
| Fallback policy | Defines approved fallback paths for specific failure reasons. |
| Circuit breaker | Stops repeated attempts to an endpoint after failures. |
| Bulkhead | Isolates endpoint concurrency so one path cannot consume all capacity. |
| Backpressure | Rejects excess work when local guardrails are exceeded. |
| Capacity estimator | Converts workload intake into planning demand and compares it with synthetic endpoint envelopes. |
| Telemetry writer | Emits deterministic JSONL events for review and tests. |

## Data Flow

1. A YAML scenario defines endpoints, fallback rules, guardrails, and synthetic workload requests.
2. The CLI loads the scenario and validates it with Pydantic.
3. The simulator expands request counts into deterministic request events.
4. Routing, fallback, circuit breaker, bulkhead, and backpressure decisions are evaluated in order.
5. JSONL telemetry is written locally.
6. Capacity reports are generated from separate workload intake files.

## Runtime Boundary

The simulator has no network client and no cloud SDK dependency. It does not resolve service names, credentials, private links, or provider metadata. All values in `config/` and `templates/` are placeholders for planning discussion.
