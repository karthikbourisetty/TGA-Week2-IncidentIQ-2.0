# Payments API upstream timeout — INC-190

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-190

## Original Week 1 record
- Incident ID: INC-190
- Date: 2026-11-28
- Application: Payments API
- Severity: P2
- Recorded root cause: Upstream timeout
- Recovery minutes: 37

## Synthetic incident summary
Event publication delayed completion of payment requests. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Request traces showed Kafka publish acknowledgments arriving late. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Upstream timeout. In this fictional investigation, an upstream Kafka acknowledgment exceeded the configured timeout.

## Synthetic mitigation and recovery
Coordinated broker health review and limited noncritical publishing. Acknowledgment latency and API errors recovered. The original record reports 37 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Monitor publish latency and enforce retry backoff. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-190
- Application: APP-PAY
- Component: CMP-PAY-GW
- Root cause: RC-UPSTREAM-TIMEOUT
- Team: TEAM-PAYMENTS
- Runbook: RB-PAY-002
- Policies: POL-ESCALATION, POL-RCA
