# Airflow scheduler delay

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-AF-001  
Application ID: APP-AF  
Component ID: CMP-AF-SCHED  
Root cause ID: RC-SCHEDULER-DELAY  
Owner: TEAM-ORCHESTRATION

## Trigger and scope
Use when Airflow exhibits symptoms consistent with scheduler delay. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Scheduler heartbeat and task queue timestamps showed delayed scheduling. Check whether this pattern is present; absence does not rule out other causes.
2. Scheduler metrics showed elevated metadata query latency. Check whether this pattern is present; absence does not rule out other causes.
3. Scheduler heartbeat gaps coincided with resource pressure. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: paused noncritical DAG parsing workload with owner approval. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: reduced competing scheduler workload and confirmed metadata health. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: restored available scheduler resources under the approved change process. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Scheduler heartbeat stabilized and eligible tasks began on schedule.
- Ready task backlog declined and scheduling resumed.
- Heartbeats and task start delays recovered.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-ORCHESTRATION if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Monitor DAG parsing duration and queue delay.
- Track metadata database latency and scheduler utilization.
- Reserve scheduler capacity and alert on heartbeat gaps.
