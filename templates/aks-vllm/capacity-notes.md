# AKS/vLLM Capacity Notes

These templates are illustrative placeholders. Do not deploy them as-is.

## Replace In A Private Deployment Context

- Namespace.
- Image registry and tag.
- Model name and model storage path.
- Node pool, accelerator, and scheduling constraints.
- Resource requests and limits.
- Autoscale bounds and scale signals.

## Validate

- Token throughput by model and precision.
- P50, P95, and P99 latency under representative prompts.
- Queue behavior when pods saturate.
- Cold start and rolling update behavior.
- Gateway timeout and retry settings.

No exact throughput or availability commitment is implied by these placeholders.
