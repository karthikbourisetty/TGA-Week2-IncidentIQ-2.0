# Spark data skew

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-SPK-002  
Application ID: APP-SPK  
Component ID: CMP-SPK-EXEC  
Root cause ID: RC-DATA-SKEW  
Owner: TEAM-DATA

## Trigger and scope
Use when Spark exhibits symptoms consistent with data skew. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Stage metrics showed uneven partition runtimes and shuffle sizes. Check whether this pattern is present; absence does not rule out other causes.
2. Job diagnostics showed one partition with disproportionate input. Check whether this pattern is present; absence does not rule out other causes.
3. Stage diagnostics showed a small number of oversized join partitions. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: repartitioned the affected workload using an approved configuration. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: applied an approved skew-aware processing configuration. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: adjusted the join strategy and replayed the affected job. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Task runtimes became more balanced and outputs reconciled.
- Shuffle completion improved and record counts matched.
- Join stage completed and output totals reconciled.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-DATA if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Monitor partition distributions and hot keys.
- Test skew handling on uneven synthetic datasets.
- Track join-key frequency and partition sizes.
