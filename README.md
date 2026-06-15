# Foundry Resilience and Scalability Simulator

This repository is a public-safe scaffold for planning Azure AI Foundry
resilience, gateway routing, fallback behavior, and open model capacity tests.
It uses synthetic examples only. The simulator runs locally, requires no cloud
credentials, and makes no outbound network calls.

The repository path intentionally follows the requested public repo spelling:
`resilence-scalability-foundry`.

## What Is Included

- Deterministic Python simulator for gateway routing, fallback, circuit breaker,
  bulkhead isolation, backpressure, capacity estimation, and JSONL telemetry.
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

## Quick Start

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

## Design Principles

- Local first: deterministic behavior without live services.
- Gateway owned: routing and fallback policy stay outside application code.
- Evidence before scaling: capacity plans must be backed by target environment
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
