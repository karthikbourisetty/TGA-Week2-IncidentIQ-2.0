# Kafka broker saturation — INC-141

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-141

## Original Week 1 record
- Incident ID: INC-141
- Date: 2026-10-30
- Application: Kafka
- Severity: P2
- Recorded root cause: Broker saturation
- Recovery minutes: 66

## Synthetic incident summary
Payment event publishing slowed and Spark processing fell behind. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Broker metrics showed disk and request queue pressure. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Broker saturation. In this fictional investigation, high sustained event volume exhausted broker throughput headroom.

## Synthetic mitigation and recovery
Coordinated approved producer throttling and reviewed partition distribution. Queue pressure eased and downstream consumption caught up. The original record reports 66 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Track disk throughput, request queues and lag. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-141
- Application: APP-KAFKA
- Component: CMP-KAFKA-BROKER
- Root cause: RC-BROKER-SATURATION
- Team: TEAM-STREAMING
- Runbook: RB-KAFKA-001
- Policies: POL-ESCALATION, POL-RCA
