# Azure AI Foundry Resilience Reference Architecture

This repository is a public-safe reference architecture for reviewing Azure AI
Foundry resilience, gateway-owned routing, regional fallback, open-model
fallback, bulkhead isolation, backpressure, telemetry, and evidence-based
capacity planning.

The Python simulator is included as a validation harness for the architecture.
It is not the primary artifact, not a production implementation, and not a cloud
deployment guide. It runs locally, requires no cloud credentials, and makes no
outbound network calls.

The repository path intentionally follows the requested public repo spelling:
`resilence-scalability-foundry`.

## What Is Included

- Public-safe architecture documentation for AI gateway routing, regional
  fallback, cross-provider/open-model fallback, batch protection, recovery, and
  capacity evidence.
- C4 Context, Container, Component, and regional fallback views in
  `docs/architecture.md`.
- Editable Draw.io source under `docs/diagrams/` for architecture review and
  slide reuse.
- Resilience invariants and pattern notes covering API Gateway, Circuit Breaker,
  Bulkhead, Backpressure, Observable Degradation, and evidence-before-scaling.
- Deterministic Python validation harness for gateway routing, fallback, circuit
  breaker, bulkhead isolation, backpressure, capacity estimation, and JSONL
  telemetry.
- CLI commands for running a local scenario and generating a capacity report.
- Public-safe YAML examples for routing, fallback, workload intake, and scenario
  simulation.
- Workshop docs, public safety notes, proof-of-capacity test plan, and ADRs.
- Illustrative APIM and AKS/vLLM templates with placeholders only.
- Pytest coverage and a public safety validation script.

## Public Safety Boundary

Do not add customer names, people names, internal opportunity evidence,
nonpublic hostnames, real cloud identifiers, credentials, or exact capacity
promises. All capacity values here are illustrative. Validate in the target
tenant, region, model, and deployment mode before making an operational decision.

## Architecture Review Path

1. Start with `docs/architecture.md` for the reference architecture, C4 views,
  fallback implementation model, usage flows, and review checklist.
2. Open `docs/diagrams/foundry-resilience-reference.drawio` in diagrams.net or
  Draw.io for editable C4 and regional fallback diagrams.
3. Review `docs/patterns.md` for the resilience invariants, pattern rationale,
  trade-offs, and public-safe guarantees.
4. Use `docs/proof-of-capacity-test-plan.md` and `docs/capacity-planning.md` to
  plan target-environment validation before scaling decisions.
5. Run the local simulator only when you want deterministic evidence that a
  proposed routing or fallback policy behaves as expected.

## Validation Harness Quick Start

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
python -m pytest
```

Run a local fallback scenario:

```powershell
python -m foundry_resilience_sim.cli simulate --scenario config/capacity-scenarios.example.yaml --output .tmp/telemetry.jsonl
```

Generate a capacity report:

```powershell
python -m foundry_resilience_sim.cli capacity-report --input config/workload-intake.example.yaml --output .tmp/capacity-report.md
```

Run the public safety scan:

```powershell
python tools/validate_public_safety.py --root .
```

## Architecture Principles

- Reference first: documentation and diagrams are the review surface; code is
  supporting evidence.
- Gateway owned: routing and fallback policy stay outside application code.
- Explicit fallback: regional and open-model fallback paths must be approved by
  policy, capability, and failure reason.
- Isolated degradation: circuit breakers, bulkheads, and backpressure prevent one
  failing endpoint or workload class from consuming the whole path.
- Observable by default: routing, fallback, rejection, and recovery decisions
  must be visible in telemetry.
- Evidence before scaling: capacity plans must be backed by target-environment
  measurement.
- Placeholders only: templates are illustrative and must be adapted safely.

## Repository Layout

```text
src/foundry_resilience_sim/  Python package and CLI
config/                      Synthetic YAML examples
docs/                        Workshop, architecture, and planning material
templates/                   Placeholder-only infrastructure templates
tools/                       Public safety validation
tests/                       Unit and safety tests
```

## License

MIT. See `LICENSE`.
