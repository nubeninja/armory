# SRE and Observability

SLIs, SLOs, SLAs, error budgets, reliability engineering, incident and problem management, capacity and performance engineering, observability stacks, chaos engineering, resilience and DR testing.

## Contents
1. Reliability targets: SLI, SLO, SLA
2. Error budgets and policies
3. Observability architecture
4. Tool selection
5. Alerting
6. Incident management
7. Problem management and postmortems
8. Capacity and performance engineering
9. Chaos engineering and resilience testing
10. DR testing
11. Observability design deliverables

---

## 1. Reliability targets

- **SLI:** a measured ratio of good events to valid events (for example successful requests / total requests; requests faster than 300 ms / total requests).
- **SLO:** target for an SLI over a window (for example 99.9% of requests succeed over 28 days).
- **SLA:** contractual promise with consequences; set looser than the SLO.
- Choose SLIs from the user's perspective: availability, latency, freshness (data pipelines), correctness, throughput.
- Allowed downtime per 30 days (arithmetic, not provider promises): 99% ≈ 7.2 h, 99.5% ≈ 3.6 h, 99.9% ≈ 43.2 min, 99.95% ≈ 21.6 min, 99.99% ≈ 4.3 min.
- Composite availability of serial dependencies is the product of their availabilities; a 99.99% SLO on top of a 99.9% dependency without redundancy is not achievable.
- Provider SLAs are financial commitments, not engineering guarantees; check each service's SLA page and its conditions (for example multi-AZ deployment requirements).

SLO spec template:
```yaml
service: checkout-api
sli:
  type: availability
  good: http_requests_total{code!~"5.."}
  valid: http_requests_total
objective: 99.9
window: 28d
owner: team-payments
alerting: multiwindow-burn-rate
```
(OpenSLO is an open spec for SLO definitions; tools like Sloth or Pyrra generate Prometheus rules.)

## 2. Error budgets and policies

Error budget = 1 − SLO. Policy example: if the budget is exhausted in the window, freeze non-critical feature releases for that service and prioritize reliability work until burn returns to normal; if budget remains, teams may take more release risk. Agree the policy with product owners in advance.

## 3. Observability architecture

Signals: metrics, logs, traces, profiles, events; plus RUM and synthetics for user experience.

Reference pipeline:
```
Apps (OTel SDK / auto-instrumentation) ─┐
Infra (node/kube/cloud metrics) ────────┼─► OTel Collector (agent + gateway: batch, filter, redact PII, tail sampling)
Logs (stdout, files) ───────────────────┘        │
                                                  ├─► Metrics backend (Prometheus/Mimir/Thanos, managed Prometheus, vendor)
                                                  ├─► Logs backend (Loki, OpenSearch/ELK, cloud logging, vendor)
                                                  └─► Traces backend (Tempo, Jaeger, X-Ray/App Insights/Cloud Trace, vendor)
Grafana / vendor UI ◄── dashboards, SLOs, alerts ──► On-call (PagerDuty, Opsgenie, incident.io, etc.) ──► ITSM
```

Design rules:
- Standardize on **OpenTelemetry** for instrumentation to avoid backend lock-in.
- Correlation: trace IDs in logs; exemplars linking metrics to traces; consistent resource attributes (service.name, deployment.environment, team).
- Cardinality control: avoid unbounded labels (user IDs, request IDs) in metrics.
- Sampling: head sampling for volume control, tail sampling at the gateway for errors and slow traces.
- Retention tiers: hot (days to weeks) vs cold/archive (months to years for compliance); cost-model ingestion and retention (`finops.md`).
- Protect sensitive data: redact PII/secrets in collectors; restrict log access.

## 4. Tool selection

| Option | Strengths | Consider |
|---|---|---|
| Cloud-native (CloudWatch, Azure Monitor, Cloud Monitoring/Logging) | Integrated, no infra, native service metrics | Multi-cloud views harder; query languages differ; ingestion costs |
| Prometheus + Grafana stack (Mimir/Thanos, Loki, Tempo) or managed (AMP, Azure Managed Prometheus, GMP + Managed Grafana) | Open standards, Kubernetes-native, portable | Self-managed ops burden if not using managed offerings |
| ELK / OpenSearch | Powerful log search and analytics | Cluster sizing and ops; licence differences between Elastic and OpenSearch |
| Datadog | Broad integrations, unified UI, APM, RUM, security | Usage-based pricing can grow quickly; model hosts, custom metrics, log volume |
| New Relic | Full-stack observability with usage-based model | Model data ingest and user seats |
| Dynatrace, Splunk Observability, Honeycomb, Grafana Cloud, others | Various strengths | Evaluate against requirements |

Do not quote vendor prices; ask for quotes or check current pricing pages, and model volume drivers.

## 5. Alerting

- Alert on symptoms (SLO burn) rather than causes; page only for user-impacting, actionable issues; route the rest to tickets.
- **Multiwindow, multi-burn-rate alerts** (Google SRE Workbook): for example fast burn (2% budget in 1 h) pages; slow burn (5% in 6 h or 10% in 3 days) tickets.
- Every page links to a runbook and dashboard.
- Review alert quality monthly: pages per on-call shift, false positive rate, unactioned alerts.

## 6. Incident management

- Severity levels defined by user impact (SEV1 to SEV4) with response expectations.
- Roles: incident commander, communications lead, operations/subject matter experts, scribe.
- Lifecycle: detect, triage, mitigate (restore service first), resolve, review.
- Communication: status page, stakeholder updates at a set cadence, internal channel per incident.
- Tooling: on-call scheduling, incident channels, timeline capture, ITSM integration (ServiceNow, Jira Service Management).
- Aligns with ITIL 4 incident management practice for enterprises that use ITIL.

## 7. Problem management and postmortems

- Blameless postmortem for SEV1/SEV2 and for near misses: summary, impact, timeline, root causes and contributing factors, what went well, action items (owner, due date, priority), lessons.
- Track action items to completion; review trends quarterly (recurring causes, change-related incidents).
- Problem records for recurring incidents; known error database.

## 8. Capacity and performance engineering

- Capacity model: demand drivers (users, transactions, data growth) → resource consumption per unit → headroom policy (for example N+1 zone capacity, 30% headroom) → forecast.
- Watch non-obvious limits: service quotas, IP addresses, NAT ports, DB connections, API rate limits, licence counts, GPU capacity in region.
- Performance testing: load, stress, soak, spike tests with k6, JMeter, Gatling, Locust; production-like data volumes; define pass criteria from SLOs.
- Profiling (continuous profiling with Pyroscope/Parca or vendor tools) for efficiency.

## 9. Chaos engineering and resilience testing

- Principles: hypothesis about steady state, real-world events, run in production carefully (start in staging), minimize blast radius, automate.
- Experiments: instance/pod termination, AZ impairment, dependency latency/failure, DNS failure, credential expiry, quota exhaustion, region evacuation (game day).
- Tools: AWS Fault Injection Service, Azure Chaos Studio, Chaos Mesh, LitmusChaos, Gremlin, Steadybit.
- Guardrails: stop conditions tied to alarms, approvals, communication plan.

## 10. DR testing

- Test types: tabletop walkthrough, component restore test, failover test of a service, full DR exercise, unannounced test (mature orgs).
- Measure actual RTO and RPO against targets; document gaps.
- Test restores from backups regularly (a backup never restored is a hope, not a backup); test the access path (break-glass, credentials in DR region).
- Frequency set by criticality (for example tier 1 at least annually with component tests quarterly; agree with the client).

## 11. Observability design deliverables

- SLO catalogue per service (SLI, objective, window, owner, alert policy).
- Telemetry architecture diagram (collection, pipeline, backends, access).
- Standard dashboards: service overview (RED: rate, errors, duration), infrastructure (USE: utilization, saturation, errors), business KPIs.
- Alert catalogue with routing and runbook links.
- Incident process and severity matrix.
- Retention and cost model.
- DR and chaos test plan.
