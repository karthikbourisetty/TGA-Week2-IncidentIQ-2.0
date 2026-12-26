# Airflow DAG dependency failure

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-AF-002  
Application ID: APP-AF  
Component ID: CMP-AF-SCHED  
Root cause ID: RC-DAG-DEPENDENCY  
Owner: TEAM-ORCHESTRATION

## Trigger and scope
Use when Airflow exhibits symptoms consistent with dag dependency. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Task states showed the upstream prerequisite had failed. Check whether this pattern is present; absence does not rule out other causes.
2. Sensor logs showed an expected upstream partition was missing. Check whether this pattern is present; absence does not rule out other causes.
3. DAG state showed an unexpected upstream task status. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: verified upstream output and reran the failed prerequisite with owner approval. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: confirmed the missing partition with its owner and resumed once available. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: restored the approved dependency configuration and replayed the affected run. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Dependent tasks completed with validated outputs.
- Sensor completed and downstream results reconciled.
- Expected task sequence and output checks passed.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-ORCHESTRATION if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Add upstream completion monitoring and retry checks.
- Add late-arrival alerts and explicit freshness checks.
- Test dependency configurations in staging.
