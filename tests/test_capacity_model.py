from pathlib import Path

from foundry_resilience_sim.capacity_model import estimate_capacity, render_capacity_report
from foundry_resilience_sim.config_loader import load_workload_intake


def test_capacity_estimator_sums_requests_tokens_and_concurrency() -> None:
    intake = load_workload_intake(Path("config/workload-intake.example.yaml"))

    estimate = estimate_capacity(intake)

    assert estimate.required_requests_per_minute > 0
    assert estimate.required_tokens_per_minute > estimate.required_requests_per_minute
    assert estimate.available_requests_per_minute == 180
    assert estimate.available_tokens_per_minute == 270000


def test_capacity_report_contains_validation_caveat() -> None:
    intake = load_workload_intake(Path("config/workload-intake.example.yaml"))
    estimate = estimate_capacity(intake)

    report = render_capacity_report(intake, estimate)

    assert "Validate values in the target tenant" in report
    assert "Overall" in report
