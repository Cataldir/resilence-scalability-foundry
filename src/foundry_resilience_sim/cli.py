"""Command line interface for the local simulator."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from foundry_resilience_sim.capacity_model import estimate_capacity, render_capacity_report
from foundry_resilience_sim.config_loader import (
    ConfigLoadError,
    load_scenario,
    load_workload_intake,
)
from foundry_resilience_sim.simulator import run_simulation


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""

    parser = argparse.ArgumentParser(
        prog="foundry-resilience-sim",
        description="Run local-only Foundry resilience simulations and capacity reports.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    simulate = subparsers.add_parser("simulate", help="run a local simulation scenario")
    simulate.add_argument("--scenario", type=Path, required=True, help="path to scenario YAML")
    simulate.add_argument("--output", type=Path, required=True, help="path for JSONL telemetry")
    simulate.set_defaults(func=_simulate)

    report = subparsers.add_parser("capacity-report", help="generate a Markdown capacity report")
    report.add_argument("--input", type=Path, required=True, help="path to workload intake YAML")
    report.add_argument("--output", type=Path, required=True, help="path for Markdown report")
    report.set_defaults(func=_capacity_report)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI."""

    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ConfigLoadError as exc:
        parser.error(str(exc))
    return 2


def _simulate(args: argparse.Namespace) -> int:
    scenario = load_scenario(args.scenario)
    result = run_simulation(scenario, args.output)
    counts = ", ".join(f"{name}={count}" for name, count in sorted(result.counts.items()))
    print(f"wrote telemetry to {result.telemetry_path}")
    print(f"events: {counts}")
    return 0


def _capacity_report(args: argparse.Namespace) -> int:
    intake = load_workload_intake(args.input)
    estimate = estimate_capacity(intake)
    report = render_capacity_report(intake, estimate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8", newline="\n")
    print(f"wrote capacity report to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
