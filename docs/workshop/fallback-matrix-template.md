# Fallback Matrix Template

| Source endpoint | Failure reason | Allowed fallback | Capability required | User experience | Owner approval |
| --- | --- | --- | --- | --- | --- |
| managed-chat-primary | circuit_open | self-hosted-chat-fallback | chat | Continue with possible latency change |  |
| managed-chat-primary | bulkhead_rejected | self-hosted-chat-fallback | chat | Continue when fallback has room |  |
| managed-chat-primary | backpressure_rejected | none | chat | Reject early with retry guidance |  |

## Review Questions

- Does the fallback preserve the expected user experience?
- Does the fallback meet data handling constraints?
- Is fallback visible in telemetry?
- Does the gateway avoid unbounded retries?
- Can recovery be observed without manual intervention?
