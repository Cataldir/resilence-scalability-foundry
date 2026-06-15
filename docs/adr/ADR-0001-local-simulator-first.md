# ADR-0001: Local Simulator First

## Status

Accepted

## Context

The repository must be safe to publish and useful without credentials, live services, or private deployment values.

## Decision

Build the executable artifact as a deterministic local simulator. It reads YAML, writes JSONL, and avoids cloud SDKs or network clients.

## Consequences

- Tests can run offline.
- Workshop examples are repeatable.
- Real capacity still requires target-environment validation.
