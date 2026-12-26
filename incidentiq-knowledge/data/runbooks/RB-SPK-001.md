# Spark executor memory issues

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-SPK-001  
Application ID: APP-SPK  
Component ID: CMP-SPK-EXEC  
Root cause ID: RC-EXECUTOR-MEMORY  
Owner: TEAM-DATA

## Trigger and scope
Use when Spark exhibits symptoms consistent with executor memory. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Job diagnostics showed executor losses and high garbage collection time. Check whether this pattern is present; absence does not rule out other causes.
2. Executor diagnostics showed allocation failures during aggregation. Check whether this pattern is present; absence does not rule out other causes.
3. Executor metrics showed increased garbage collection pauses. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: reduced partition size and replayed only the affected batch with approval. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: adjusted the approved job configuration to reduce aggregation pressure. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: reduced concurrent tasks and reran the affected partition. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Executor stability and output reconciliation checks passed.
- The job completed and output totals reconciled.
- Task retries subsided and throughput recovered.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-DATA if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Monitor partition sizes and memory utilization.
- Load-test aggregations with representative volume.
- Tune task concurrency and alert on GC pressure.
