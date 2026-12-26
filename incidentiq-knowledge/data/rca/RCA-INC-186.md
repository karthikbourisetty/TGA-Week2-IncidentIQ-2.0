# Kafka broker saturation — INC-186

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-186

## Original Week 1 record
- Incident ID: INC-186
- Date: 2026-11-24
- Application: Kafka
- Severity: P3
- Recorded root cause: Broker saturation
- Recovery minutes: 52

## Synthetic incident summary
Consumer lag rose while payment event acknowledgments slowed. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Broker CPU and request queue metrics rose with producer traffic. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Broker saturation. In this fictional investigation, a producer traffic burst exceeded available broker capacity.

## Synthetic mitigation and recovery
Reduced noncritical producer traffic with owner approval and allowed queues to drain. Broker request latency and consumer lag recovered. The original record reports 52 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Monitor broker utilization and capacity-test peak traffic. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-186
- Application: APP-KAFKA
- Component: CMP-KAFKA-BROKER
- Root cause: RC-BROKER-SATURATION
- Team: TEAM-STREAMING
- Runbook: RB-KAFKA-001
- Policies: POL-ESCALATION, POL-RCA
