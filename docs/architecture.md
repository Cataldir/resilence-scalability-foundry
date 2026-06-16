# Architecture

This repository describes a public-safe reference architecture for resilient AI
inference through a gateway. The simulator is a validation harness for policy
behavior, not the architecture itself and not a deployment guide.

All examples are synthetic. The architecture uses placeholder regions, endpoint
names, capacities, and templates so the repository can be reviewed publicly
without exposing private tenants, hostnames, contacts, identifiers, exact quotas,
or operational commitments.

## Architecture Basis

| Source | Principle used here | Application in this repository |
| --- | --- | --- |
| C4 Model | Describe architecture through Context, Container, Component, and Deployment views. | This document provides reviewable views at each level; the editable source is `docs/diagrams/foundry-resilience-reference.drawio`. |
| Azure Well-Architected Framework, Reliability pillar | Design for resilience, recovery, operations, and simplicity. | Fallback, circuit breaking, backpressure, recovery drills, and telemetry are first-class architecture concerns. |
| microservices.io API Gateway pattern | Put a single entry point between clients and backend services. | The gateway owns routing, fallback, overload behavior, and telemetry so applications do not embed endpoint ladders. |
| microservices.io Circuit Breaker pattern | Prevent repeated calls to failing dependencies from cascading. | The gateway fails fast for unhealthy endpoints and probes recovery through half-open transitions. |
| Domain-Driven Design | Keep policy boundaries explicit. | Application workloads, gateway policy, model serving, and evidence/telemetry are separate bounded concerns. |

Reference sources: https://c4model.com/,
https://learn.microsoft.com/azure/well-architected/reliability/,
https://microservices.io/patterns/apigateway.html, and
https://microservices.io/patterns/reliability/circuit-breaker.html.

## Scope

| In scope | Out of scope |
| --- | --- |
| Public-safe architecture review material. | Production deployment instructions. |
| Gateway-owned routing and explicit fallback policy. | Customer-specific endpoint names, hostnames, or cloud identifiers. |
| Managed Foundry, regional fallback, and self-hosted open-model fallback concepts. | Exact quotas, availability commitments, or roadmap claims. |
| Circuit breaker, bulkhead, backpressure, telemetry, and recovery flows. | Replacing target-environment validation with synthetic numbers. |
| Deterministic simulator evidence for policy behavior. | Live cloud calls or SDK-based provisioning. |

## Quality Attributes

| Attribute | Architectural response | Review evidence |
| --- | --- | --- |
| Reliability | Explicit fallback, circuit breaker, recovery flow, fail-closed policy. | Fallback matrix, scenario telemetry, game-day notes. |
| Scalability | Bulkhead isolation, workload classes, backpressure, capacity intake. | Capacity report and target-environment proof-of-capacity test. |
| Modifiability | Routing policy is external to application code. | Policy files and gateway-owned ADRs. |
| Operability | Routing, fallback, rejection, and recovery decisions are observable. | JSONL telemetry schema and proof-of-capacity test plan. |
| Public safety | Synthetic examples only and scanner coverage for text and diagram sources. | Public safety scan and placeholder-only templates. |

## Architecture Invariants and Guarantees

These are design guarantees for the reference architecture when implemented as
specified and validated in the target environment. They are not platform capacity
or availability commitments.

| Invariant | Guarantee | Review question |
| --- | --- | --- |
| Gateway owns routing. | Application code calls a stable gateway contract and does not know endpoint order. | Can an application bypass gateway policy? |
| Fallback is explicit. | A fallback path is used only when source, target, capability, failure reason, and attempt budget match policy. | Is every fallback approved in the matrix? |
| Circuit breaker fails fast. | Repeated failures open the circuit and prevent cascading calls until recovery probing. | Are thresholds and recovery ticks tested? |
| Bulkheads isolate capacity. | Each endpoint or workload class has a bounded concurrency envelope. | Can batch load starve interactive traffic? |
| Backpressure is protective. | When queue or utilization guardrails are exceeded, work is rejected or deferred visibly. | Do callers see a controlled rejection contract? |
| Degradation is observable. | Fallback, rejection, and recovery are emitted as telemetry events. | Can reviewers reconstruct a degraded request path? |
| Evidence precedes scaling. | Synthetic estimates identify hypotheses; target-environment tests drive scaling decisions. | Is the recommendation backed by measured data? |
| Public artifacts stay anonymous. | Shared docs, diagrams, configs, and templates contain no private names, identifiers, hostnames, or exact quota claims. | Does the public safety scan pass? |

## C4 Context View

Viewpoint: C4 System Context. The AI inference gateway is the system under
review. It mediates application traffic to managed and self-hosted model-serving
paths while emitting evidence for architecture and operations review.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {
	'primaryColor':'#FFB3BA',
	'primaryTextColor':'#000',
	'primaryBorderColor':'#FF8B94',
	'lineColor':'#BAE1FF',
	'secondaryColor':'#BAE1FF',
	'tertiaryColor':'#FFFFFF'
}}}%%
flowchart LR
	 user["Application workload\ninteractive or batch"]
	 reviewer["Architect or platform reviewer"]

	 subgraph boundary["Reference architecture boundary"]
		  gateway["AI inference gateway\nstable contract, policy-owned routing"]
		  evidence["Telemetry and evidence store\nrouting, fallback, rejection, recovery"]
		  harness["Validation harness\nlocal deterministic simulator"]
	 end

	 foundryPrimary["Managed AI Foundry endpoint\nprimary region"]
	 foundryRegional["Managed AI Foundry endpoint\nsecondary region"]
	 openModel["Self-hosted open model endpoint\nvalidated deployment mode"]

	 user -->|request| gateway
	 gateway -->|primary route| foundryPrimary
	 gateway -->|approved regional fallback| foundryRegional
	 gateway -->|approved open-model fallback| openModel
	 gateway -->|decision events| evidence
	 harness -->|synthetic scenario telemetry| evidence
	 reviewer -->|reviews diagrams, policies, and evidence| boundary
```

## C4 Container View

Viewpoint: C4 Container. Containers are logical runtime responsibilities, not a
prescriptive product deployment.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {
	'primaryColor':'#FFB3BA',
	'primaryTextColor':'#000',
	'primaryBorderColor':'#FF8B94',
	'lineColor':'#BAE1FF',
	'secondaryColor':'#BAE1FF',
	'tertiaryColor':'#FFFFFF'
}}}%%
flowchart TB
	 client["Client application\nuses one inference contract"]

	 subgraph gatewayBoundary["AI inference gateway"]
		  gatewayApi["Gateway API\nrequest intake and response contract"]
		  policyStore["Routing and fallback policy\npriority, capability, allowed reasons"]
		  resilience["Resilience controls\ncircuit breaker, bulkhead, backpressure"]
		  telemetry["Telemetry emitter\nJSONL locally, observability in target environment"]
	 end

	 capacity["Capacity evidence workflow\nintake, report, proof-of-capacity test"]
	 primary["Managed model endpoint\nprimary region"]
	 secondary["Managed model endpoint\nsecondary region"]
	 selfHosted["Self-hosted open model endpoint\nvalidated runtime"]

	 client --> gatewayApi
	 gatewayApi --> policyStore
	 gatewayApi --> resilience
	 resilience --> primary
	 resilience --> secondary
	 resilience --> selfHosted
	 resilience --> telemetry
	 telemetry --> capacity
	 capacity --> policyStore
```

## C4 Component View

Viewpoint: C4 Component inside the gateway policy layer.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {
	'primaryColor':'#FFB3BA',
	'primaryTextColor':'#000',
	'primaryBorderColor':'#FF8B94',
	'lineColor':'#BAE1FF',
	'secondaryColor':'#BAE1FF',
	'tertiaryColor':'#FFFFFF'
}}}%%
flowchart LR
	 request["Inbound request"]
	 classifier["Request classifier\ncapability and workload class"]
	 resolver["Policy resolver\nroute order and fallback eligibility"]
	 pressure["Backpressure guard\nqueue and utilization thresholds"]
	 breaker["Circuit breaker registry\nclosed, open, half-open"]
	 bulkhead["Bulkhead manager\nper-path concurrency limits"]
	 executor["Endpoint executor\nbounded call attempt"]
	 fallback["Fallback evaluator\nallowed reason and attempt budget"]
	 response["Response or controlled rejection"]
	 events["Telemetry writer\ndecision trail"]

	 request --> classifier --> resolver --> pressure --> breaker --> bulkhead --> executor --> response
	 executor -->|eligible failure| fallback --> resolver
	 pressure -->|rejected| events
	 breaker -->|opened or probed| events
	 bulkhead -->|rejected| events
	 executor -->|success or failure| events
	 fallback -->|fallback selected or denied| events
```

## Deployment and Regional Fallback View

Viewpoint: C4 Deployment. This is a reference topology for review. Replace every
placeholder with target-environment values in private implementation material.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {
	'primaryColor':'#FFB3BA',
	'primaryTextColor':'#000',
	'primaryBorderColor':'#FF8B94',
	'lineColor':'#BAE1FF',
	'secondaryColor':'#BAE1FF',
	'tertiaryColor':'#FFFFFF'
}}}%%
flowchart LR
	 subgraph regionA["validate-target-region-a"]
		  ingressA["Gateway ingress"]
		  gatewayA["Gateway policy runtime"]
		  foundryA["Managed Foundry deployment\nprimary"]
		  telemetryA["Telemetry sink"]
		  ingressA --> gatewayA --> foundryA
		  gatewayA --> telemetryA
	 end

	 subgraph regionB["validate-target-region-b"]
		  gatewayB["Gateway policy runtime\nregional fallback"]
		  foundryB["Managed Foundry deployment\nsecondary"]
		  gatewayB --> foundryB
	 end

	 subgraph openRuntime["validated open-model runtime"]
		  openGateway["Open-model serving gateway"]
		  openEndpoint["Self-hosted model endpoint"]
		  openGateway --> openEndpoint
	 end

	 gatewayA -->|circuit open or regional failure, policy-approved| gatewayB
	 gatewayA -->|capability-approved open-model fallback| openGateway
	 gatewayB -->|shared decision events| telemetryA
	 openGateway -->|shared decision events| telemetryA
```

## Reference Fallback Implementation

Fallback is a gateway behavior. Applications do not carry endpoint ladders,
provider-specific retry trees, or regional decision logic.

1. Classify the request by capability, workload class, and degradation tolerance.
2. Load the route order and fallback matrix from gateway-owned policy.
3. Apply global and workload-specific backpressure before consuming endpoint
	capacity.
4. For the selected endpoint, check circuit state and bulkhead availability.
5. Attempt the call with bounded timeout and bounded attempt budget.
6. On success, return the response and emit route telemetry.
7. On failure, evaluate whether the failure reason is approved for fallback from
	the source endpoint to a target endpoint with the required capability.
8. If approved, emit fallback telemetry and repeat the guarded attempt against
	the fallback endpoint.
9. If no approved path exists, fail closed with a controlled rejection and emit
	denial telemetry.
10. During recovery, allow only half-open probe traffic before closing the
	 circuit.

## Fallback Ladder

| Step | Path | Allowed when | Expected degradation behavior |
| --- | --- | --- | --- |
| 1 | Managed primary region | Endpoint is healthy, circuit is closed, and capacity guardrails allow the request. | Normal response path. |
| 2 | Managed secondary region | Primary regional path is unavailable or circuit-open and the policy approves regional fallback for the capability. | Possible latency change; telemetry marks regional fallback. |
| 3 | Self-hosted open-model endpoint | Managed paths are unavailable or overloaded, capability matches, and product/platform review accepts quality, data, and cost differences. | Observable degraded mode; no claim of identical model behavior. |
| 4 | Controlled rejection | No approved route remains or backpressure guardrails are exceeded. | Caller receives a bounded failure contract and telemetry records the reason. |

## Usage Flows

### Normal Interactive Flow

1. The application sends an interactive request to the stable gateway contract.
2. The classifier identifies the required capability and interactive workload
	class.
3. The gateway selects the primary managed endpoint by policy.
4. Circuit breaker, bulkhead, and backpressure checks pass.
5. The request succeeds and telemetry records endpoint, capability, latency,
	token counts, and outcome.

### Regional Fallback Flow

1. The primary regional endpoint fails or crosses the circuit breaker threshold.
2. The circuit opens and the gateway stops repeated calls to the failing path.
3. The fallback matrix authorizes the secondary regional endpoint for the same
	capability and failure reason.
4. The gateway routes the request to the secondary regional path.
5. Telemetry records the source endpoint, fallback endpoint, failure reason,
	circuit state, and degraded-mode marker.

### Cross-Provider and Open-Model Fallback Flow

1. Managed model-serving paths are unavailable, overloaded, or disallowed by
	current circuit state.
2. The gateway checks whether an open-model endpoint is approved for the required
	capability.
3. Product and platform owners accept any quality, safety, latency, data, or cost
	delta before enabling the route.
4. The gateway sends the request to the self-hosted open-model endpoint through
	the same guarded path.
5. Telemetry marks the deployment mode and fallback reason so downstream review
	can distinguish normal service from degraded service.

### Batch and Backpressure Flow

1. Batch work enters through its own workload class or route policy.
2. The gateway applies batch-specific queue, utilization, and bulkhead limits.
3. Interactive capacity remains isolated from batch demand.
4. When guardrails are exceeded, batch work is deferred or rejected through a
	controlled contract.
5. Rejection and queue-depth telemetry provide evidence for scheduling, capacity,
	or policy changes.

### Capacity Evidence Flow

1. Reviewers collect measured request rate, token distribution, latency, retry,
	fallback, and rejection data from the target environment.
2. The capacity intake file records synthetic or measured planning values with
	clear provenance.
3. The capacity report identifies candidate bottlenecks and hypotheses.
4. The proof-of-capacity test validates those hypotheses in the target tenant,
	region, model, and deployment mode.
5. Scaling recommendations are made only after measured evidence supports them.

### Recovery and Game-Day Flow

1. A controlled drill injects endpoint failure, regional unavailability, overload,
	or recovery conditions.
2. Reviewers confirm circuit-open, fallback, backpressure, and controlled
	rejection behavior.
3. The gateway allows half-open probe traffic after the recovery interval.
4. Successful probes close the circuit; failed probes keep the path open.
5. Game-day notes capture observed behavior, gaps, and policy changes without
	adding private identifiers to public artifacts.

## Logical Components

| Component | Responsibility |
| --- | --- |
| Gateway router | Chooses an endpoint from a routing policy. |
| Fallback policy | Defines approved fallback paths for specific failure reasons. |
| Circuit breaker | Stops repeated attempts to an endpoint after failures. |
| Bulkhead | Isolates endpoint concurrency so one path cannot consume all capacity. |
| Backpressure | Rejects or defers excess work when guardrails are exceeded. |
| Capacity estimator | Converts workload intake into planning demand and compares it with synthetic endpoint envelopes. |
| Telemetry writer | Emits deterministic decision events for review and tests. |

## Simulator Data Flow

1. A YAML scenario defines endpoints, fallback rules, guardrails, and synthetic
	workload requests.
2. The CLI loads the scenario and validates it with Pydantic.
3. The simulator expands request counts into deterministic request events.
4. Routing, fallback, circuit breaker, bulkhead, and backpressure decisions are
	evaluated in order.
5. JSONL telemetry is written locally.
6. Capacity reports are generated from separate workload intake files.

## Runtime Boundary

The simulator has no network client and no cloud SDK dependency. It does not
resolve service names, credentials, private links, provider metadata, or live
capacity values. All values in `config/` and `templates/` are placeholders for
planning discussion.

## Architecture Review Checklist

- Does application code depend only on the gateway contract?
- Are all regional and open-model fallback routes explicit in policy?
- Are circuit breaker, bulkhead, and backpressure thresholds documented and
  tested?
- Can telemetry reconstruct normal, degraded, rejected, and recovered requests?
- Is batch traffic isolated from interactive traffic?
- Is every scaling recommendation backed by target-environment evidence?
- Do public artifacts avoid customer names, personal contacts, private
  hostnames, cloud identifiers, exact quotas, secrets, and commitments?
