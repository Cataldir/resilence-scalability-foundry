from foundry_resilience_sim.models import EndpointConfig, RoutingPolicy, WorkloadRequest
from foundry_resilience_sim.routing import Router


def test_priority_routing_selects_lowest_priority_enabled_endpoint() -> None:
    policy = RoutingPolicy(
        strategy="priority",
        endpoints=(
            EndpointConfig(
                name="fallback",
                model_family="open-chat",
                priority=2,
                capabilities=("chat",),
            ),
            EndpointConfig(
                name="primary",
                model_family="general-chat",
                priority=1,
                capabilities=("chat",),
            ),
        ),
    )
    request = WorkloadRequest(name="chat", capability="chat")

    endpoint = Router(policy).choose(request)

    assert endpoint is not None
    assert endpoint.name == "primary"


def test_routing_filters_by_capability() -> None:
    policy = RoutingPolicy(
        strategy="priority",
        endpoints=(
            EndpointConfig(name="chat", model_family="general-chat", capabilities=("chat",)),
            EndpointConfig(name="embed", model_family="embedding", capabilities=("embed",)),
        ),
    )
    request = WorkloadRequest(name="embedding", capability="embed")

    endpoint = Router(policy).choose(request)

    assert endpoint is not None
    assert endpoint.name == "embed"
