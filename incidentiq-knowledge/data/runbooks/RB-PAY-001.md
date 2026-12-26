# Payments API connection pool exhaustion

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-PAY-001  
Application ID: APP-PAY  
Component ID: CMP-PAY-POOL  
Root cause ID: RC-CONNECTION-POOL  
Owner: TEAM-PAYMENTS

## Trigger and scope
Use when Payments API exhibits symptoms consistent with connection pool. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. API pool wait and in-use connection metrics rose together. Check whether this pattern is present; absence does not rule out other causes.
2. Request traces showed long database connection hold times. Check whether this pattern is present; absence does not rule out other causes.
3. API telemetry showed connection acquisition failures. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: applied approved request throttling and restored available connections. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: reduced noncritical requests and coordinated query review with database operations. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: rolled back the affected client release under change control. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- API error rate and acquisition wait time recovered.
- Connection wait and request latency stabilized.
- The pool regained idle connections and payment checks passed.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-PAYMENTS if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Alert on pool utilization and request concurrency.
- Add query timeout and pool hold-time monitoring.
- Add client lifecycle regression tests.
