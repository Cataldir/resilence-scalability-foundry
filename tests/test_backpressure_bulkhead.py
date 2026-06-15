from foundry_resilience_sim.backpressure import BackpressureController
from foundry_resilience_sim.bulkhead import Bulkhead
from foundry_resilience_sim.models import BackpressureSettings, EndpointConfig


def test_bulkhead_rejects_when_endpoint_concurrency_is_full() -> None:
    endpoint = EndpointConfig(name="primary", model_family="general-chat", max_concurrent_requests=1)
    bulkhead = Bulkhead((endpoint,))

    assert bulkhead.try_acquire("primary", tick=0, duration_ticks=5) is True
    assert bulkhead.try_acquire("primary", tick=0, duration_ticks=5) is False
    assert bulkhead.endpoint_inflight("primary", tick=6) == 0


def test_backpressure_rejects_when_utilization_crosses_guardrail() -> None:
    controller = BackpressureController(
        BackpressureSettings(max_queue_depth=2, reject_at_queue_depth=2, reject_at_utilization=0.5)
    )

    decision = controller.evaluate(queue_depth=0, current_inflight=1, max_inflight=2)

    assert decision.allowed is False
    assert decision.reason == "utilization"
