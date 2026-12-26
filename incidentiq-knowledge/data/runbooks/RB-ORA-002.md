# Oracle connection pool exhaustion

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-ORA-002  
Application ID: APP-ORA  
Component ID: CMP-ORA-POOL  
Root cause ID: RC-CONNECTION-POOL  
Owner: TEAM-DATABASE

## Trigger and scope
Use when Oracle exhibits symptoms consistent with connection pool. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Client pool diagnostics showed all connections checked out. Check whether this pattern is present; absence does not rule out other causes.
2. Pool telemetry showed pending requests rising while idle capacity fell. Check whether this pattern is present; absence does not rule out other causes.
3. Pool traces showed connections held after request completion. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: reduced concurrent noncritical work and cleared idle connections through the approved procedure. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: throttled the synthetic batch load and restored pool headroom. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: coordinated rollback of the affected client configuration. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Pool wait time and connection acquisition errors normalized.
- Pending acquisition requests drained and clients recovered.
- Connection return rate recovered and timeout errors stopped.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-DATABASE if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Track connection hold time and cap concurrency.
- Capacity-test connection pools under peak load.
- Add connection lifecycle tests and leak detection.
