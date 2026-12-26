# Kafka broker saturation — INC-166

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-166

## Original Week 1 record
- Incident ID: INC-166
- Date: 2026-11-14
- Application: Kafka
- Severity: P1
- Recorded root cause: Broker saturation
- Recovery minutes: 62

## Synthetic incident summary
Producer acknowledgments became delayed and consumer backlog increased. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Partition telemetry showed uneven broker load. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Broker saturation. In this fictional investigation, a hot partition concentrated traffic on a subset of brokers.

## Synthetic mitigation and recovery
Reduced noncritical producer traffic and coordinated an approved workload rebalance. Produce latency and consumer group lag returned to baseline. The original record reports 62 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Alert on per-broker load imbalance and producer bursts. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-166
- Application: APP-KAFKA
- Component: CMP-KAFKA-BROKER
- Root cause: RC-BROKER-SATURATION
- Team: TEAM-STREAMING
- Runbook: RB-KAFKA-001
- Policies: POL-ESCALATION, POL-RCA
