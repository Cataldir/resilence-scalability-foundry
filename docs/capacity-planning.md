# Capacity Planning

Capacity planning starts with measured workload demand. The sample intake uses synthetic values so the repository can remain public-safe.

## Inputs

- Requests per minute by traffic class.
- Average prompt and completion tokens.
- Expected latency.
- Safety margin.
- Candidate endpoint capacity envelopes.

## Local Estimate

The estimator calculates requests per minute with safety margin, tokens per minute with safety margin, and required concurrency from request rate and latency.

## Evidence Required Before Production

- Observed request distribution.
- Observed token distribution.
- Latency percentiles under representative prompts.
- Retry and fallback rates.
- Queue depth and rejection counts.
- Deployment-mode-specific model throughput.

## Decision Rule

Use the local report to identify gaps and plan a proof-of-capacity test. Do not treat sample numbers as exact quotas, availability, or roadmap commitments. Validate in the target tenant, region, model, and deployment mode.
