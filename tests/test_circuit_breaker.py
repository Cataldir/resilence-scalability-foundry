from foundry_resilience_sim.circuit_breaker import CircuitBreaker
from foundry_resilience_sim.models import CircuitBreakerSettings


def test_circuit_breaker_opens_and_half_opens_after_recovery_ticks() -> None:
    breaker = CircuitBreaker(
        CircuitBreakerSettings(failure_threshold=2, recovery_ticks=3, half_open_successes=1)
    )

    assert breaker.before_request("primary", 0) is True
    breaker.record_failure("primary", 0)
    breaker.record_failure("primary", 1)

    assert breaker.before_request("primary", 2) is False
    assert breaker.before_request("primary", 4) is True
    assert breaker.state_for("primary").state == "half_open"

    breaker.record_success("primary")

    assert breaker.state_for("primary").state == "closed"
