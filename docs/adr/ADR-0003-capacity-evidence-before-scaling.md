# ADR-0003: Capacity Evidence Before Scaling

## Status

Accepted

## Context

Capacity decisions based only on generic assumptions are fragile. Model-serving demand depends on request rate, token distribution, latency, fallback behavior, and deployment mode.

## Decision

Require measured or clearly labeled synthetic planning inputs before making scale recommendations. Public reports must state that values require validation in the target tenant, region, model, and deployment mode.

## Consequences

- Planning discussions focus on evidence.
- Placeholder values are not confused with commitments.
- Teams can update reports as better measurements become available.
