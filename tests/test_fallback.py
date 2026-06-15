from pathlib import Path

from foundry_resilience_sim.config_loader import load_scenario
from foundry_resilience_sim.simulator import run_simulation


def test_fallback_is_selected_after_forced_primary_failure(tmp_path: Path) -> None:
    scenario = load_scenario(Path("config/capacity-scenarios.example.yaml"))
    result = run_simulation(scenario, tmp_path / "telemetry.jsonl")

    fallback_events = [event for event in result.events if event["event"] == "fallback_selected"]
    completed_events = [event for event in result.events if event["event"] == "request_completed"]

    assert fallback_events
    assert any(event["endpoint"] == "self-hosted-chat-fallback" for event in completed_events)
