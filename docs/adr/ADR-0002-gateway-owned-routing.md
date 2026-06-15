# ADR-0002: Gateway-Owned Routing

## Status

Accepted

## Context

Application code should not own endpoint order, fallback ladders, or overload behavior. Those choices affect reliability, quality, cost, and operations.

## Decision

Keep routing and fallback decisions in the gateway policy. The simulator models this by evaluating routing and fallback before endpoint execution.

## Consequences

- Fallback behavior can be reviewed centrally.
- Application code stays simpler.
- Gateway telemetry must be complete enough for operational review.
