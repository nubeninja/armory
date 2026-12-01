# Solution Architecture

Requirements analysis, HLD/LLD, integration and API architecture, data flows, technology selection and PoC design.

## Contents
1. From requirements to architecture
2. Quality attribute scenarios
3. HLD vs LLD
4. Architectural styles and when to use them
5. Integration architecture
6. API architecture
7. Data flow architecture
8. Technology selection and trade-offs
9. Proof of concept design
10. Solution architecture document checklist

---

## 1. From requirements to architecture

1. Extract FRs and group them into capabilities or bounded contexts.
2. Make NFRs measurable (see `consulting-methodology.md`).
3. Identify **architecturally significant requirements (ASRs):** the few requirements that drive structure (for example 5 ms latency, data residency, 10x seasonal peak, PCI scope reduction).
4. Identify constraints and the existing landscape.
5. Choose an architectural style per context (section 4) and the key components.
6. Model key flows as sequence diagrams; check every ASR is satisfied.
7. Validate (`consulting-methodology.md` section 5) and record decisions as ADRs.

## 2. Quality attribute scenarios

Write NFRs as scenarios to make them testable:

| Source | Stimulus | Environment | Artifact | Response | Measure |
|---|---|---|---|---|---|
| End users | 5x normal checkout traffic | Black Friday peak | Checkout API | Scales out without errors | p99 < 400 ms, error rate < 0.1% |
| AZ outage | Loss of one AZ | Production | Order service | Traffic shifts to healthy AZs | No user-visible downtime > 60 s |
| Attacker | Stolen developer credential | Any | Production data | Access denied | No production data access without MFA + approval |

## 3. HLD vs LLD

| | HLD | LLD |
|---|---|---|
| Audience | Architects, leads, stakeholders | Engineers implementing it |
| Content | Context, major components, key flows, technology choices, boundaries, NFR approach | Exact resources, subnets/CIDRs, IAM policies, sizing, configuration values, naming, sequence details, error handling |
| Diagrams | C4 context and container, deployment overview | C4 component, network detail, sequence diagrams, data models |
| Templates | `templates/hld-template.md` | `templates/lld-template.md` |

## 4. Architectural styles and when to use them

| Style | Good fit | Watch out |
|---|---|---|
| Modular monolith | Small to mid teams, evolving domain, need simplicity | Enforce module boundaries or it decays |
| Microservices | Many teams needing independent deploys, different scaling profiles | Distributed system cost: networking, observability, data consistency, platform overhead |
| Serverless functions | Event-driven, spiky or low traffic, glue logic | Cold starts, execution limits, local testing, vendor-specific triggers; verify current limits |
| Event-driven (pub/sub, streaming) | Decoupling, async workflows, fan-out, audit trails | Eventual consistency, idempotency, schema evolution, ordering |
| CQRS / event sourcing | Complex domains with audit needs, different read/write scaling | High complexity; use selectively |
| Cell-based | Very large scale, blast-radius limits, tenant isolation | Routing layer and cell management overhead |
| Batch / data pipelines | Periodic processing, ETL | Scheduling, backfills, data quality |

Default bias: start with the simplest style that meets the ASRs and evolve.

### Distributed systems essentials
- Timeouts on every remote call; retries with exponential backoff and jitter only for idempotent operations; circuit breakers; bulkheads.
- Idempotency keys for writes that may be retried.
- Outbox pattern to publish events reliably with database writes; saga pattern (orchestrated or choreographed) for multi-service transactions.
- Consistency model stated per data store (strong, read-your-writes, eventual).
- Backpressure and queue-based load leveling for spikes.

## 5. Integration architecture

| Pattern | Use when | Typical services |
|---|---|---|
| Synchronous request/response (REST, gRPC) | Caller needs the answer now | API gateways, service mesh |
| Asynchronous messaging (queue) | Work distribution, load leveling | SQS, Azure Service Bus queues, Pub/Sub, RabbitMQ |
| Pub/sub events | Fan-out, decoupling | SNS/EventBridge, Event Grid, Pub/Sub, Kafka |
| Event streaming | Ordered, replayable, high-throughput streams | Kafka (MSK, Confluent, Event Hubs Kafka endpoint), Kinesis |
| File/batch transfer | Legacy partners, bulk | SFTP services, object storage drops |
| Workflow orchestration | Multi-step processes with state | Step Functions, Logic Apps/Durable Functions, Workflows, Temporal |
| iPaaS / ESB | Many SaaS integrations, low-code | MuleSoft, Boomi, Logic Apps |

Integration design checklist: contract and schema ownership, versioning, error handling and dead-letter queues, retries, ordering, delivery semantics (at-least-once is the norm; design consumers to be idempotent), security (mTLS, OAuth2 client credentials, private connectivity), observability (correlation IDs, tracing).

## 6. API architecture

- **Style:** REST for resource-oriented public APIs; gRPC for internal low-latency service-to-service; GraphQL for client-driven aggregation; async APIs (AsyncAPI spec) for events.
- **Contract-first:** OpenAPI / AsyncAPI / protobuf stored in version control, linted, used to generate clients and tests.
- **Versioning:** URI or header versioning; additive changes are non-breaking; deprecation policy with dates.
- **Security:** OAuth 2.0 / OIDC, scopes, short-lived tokens, mTLS for service-to-service, input validation, rate limiting, WAF for internet-facing APIs. Follow the OWASP API Security Top 10.
- **Gateway responsibilities:** authentication, rate limiting, request validation, routing, observability. Keep business logic out of the gateway.
- **Operational:** pagination, idempotency keys, consistent error format (RFC 9457 Problem Details), correlation IDs.

## 7. Data flow architecture

For every significant flow, document: source, destination, data classification, protocol, encryption in transit, authentication, volume and frequency, and the trust boundaries crossed. Draw a data flow diagram (DFD) with trust boundaries; it doubles as the input for threat modelling (`cloud-security.md`).

## 8. Technology selection and trade-offs

1. Define criteria from the requirements, with weights agreed with stakeholders. Typical: functional fit, NFR fit, security/compliance, operability, team skills, ecosystem maturity, cost (TCO), lock-in/exit cost, vendor viability, licensing.
2. Shortlist 2 to 4 credible options (include "do nothing / use existing" when relevant).
3. Score 1 to 5 with a one-line justification per score.
4. Present the weighted total, but make the recommendation on the narrative: which ASRs drive the choice.
5. State when to revisit.

Never choose a technology because it is popular. Cite the requirement it satisfies better than the alternatives.

Example matrix layout:

| Criterion (weight) | Option A | Option B | Option C |
|---|---|---|---|
| Functional fit (25%) | 4: ... | 5: ... | 3: ... |
| Operability (20%) | ... | ... | ... |
| Team skills (15%) | ... | ... | ... |
| Security/compliance (15%) | ... | ... | ... |
| TCO (15%) | ... | ... | ... |
| Lock-in (10%) | ... | ... | ... |
| **Weighted total** | x.x | x.x | x.x |

## 9. Proof of concept design

A PoC answers a specific question that is cheaper to test than to argue about.
- **Hypothesis:** "Aurora PostgreSQL can sustain the order workload at p99 < 20 ms with the current schema."
- **Success criteria:** measurable, agreed in advance.
- **Scope:** minimum to test the hypothesis; explicitly out of scope items.
- **Environment and data:** representative data volumes; synthetic data if sensitive.
- **Timebox:** typically 2 to 6 weeks.
- **Outputs:** results vs criteria, findings, recommendation, what would change for production.
- PoC code is labelled `PROTOTYPE` and is not promoted to production without rework.

## 10. Solution architecture document checklist

- [ ] Context, scope, stakeholders.
- [ ] FRs, NFRs (measurable), ASRs highlighted.
- [ ] Constraints, assumptions, dependencies.
- [ ] Context and container diagrams; key sequence diagrams.
- [ ] Component responsibilities and interfaces.
- [ ] Data model, classification, flows, retention.
- [ ] Integration and API contracts.
- [ ] Security, network, deployment, observability, HA/DR.
- [ ] Technology selection with rationale, ADR links.
- [ ] Cost model and risks.
- [ ] Open questions.
