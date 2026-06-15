# Game Day Runbook

## Purpose

Exercise failure and recovery paths before production exposure.

## Roles

| Role | Responsibility |
| --- | --- |
| Facilitator | Runs the exercise and tracks decisions. |
| Gateway owner | Applies routing, fallback, and throttle changes. |
| Application owner | Confirms user-visible behavior. |
| Observer | Captures telemetry and follow-ups. |

## Scenarios

1. Primary endpoint fails.
2. Primary endpoint circuit opens.
3. Fallback endpoint reaches bulkhead limit.
4. Gateway rejects traffic through backpressure.
5. Primary endpoint recovers through half-open state.

## Evidence To Capture

- Route attempts and outcomes.
- Circuit state changes.
- Fallback selections.
- Rejection reasons.
- Latency and token usage.

## Closeout

- Record what worked.
- Record gaps and owners.
- Update the fallback matrix.
- Update capacity inputs with observed values.
- Remove private details from any public shareback.
