# Kafka broker saturation

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-KAFKA-001  
Application ID: APP-KAFKA  
Component ID: CMP-KAFKA-BROKER  
Root cause ID: RC-BROKER-SATURATION  
Owner: TEAM-STREAMING

## Trigger and scope
Use when Kafka exhibits symptoms consistent with broker saturation. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Broker CPU and request queue metrics rose with producer traffic. Check whether this pattern is present; absence does not rule out other causes.
2. Broker metrics showed disk and request queue pressure. Check whether this pattern is present; absence does not rule out other causes.
3. Partition telemetry showed uneven broker load. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: reduced noncritical producer traffic with owner approval and allowed queues to drain. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: coordinated approved producer throttling and reviewed partition distribution. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: reduced noncritical producer traffic and coordinated an approved workload rebalance. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Broker request latency and consumer lag recovered.
- Queue pressure eased and downstream consumption caught up.
- Produce latency and consumer group lag returned to baseline.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-STREAMING if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Monitor broker utilization and capacity-test peak traffic.
- Track disk throughput, request queues and lag.
- Alert on per-broker load imbalance and producer bursts.
