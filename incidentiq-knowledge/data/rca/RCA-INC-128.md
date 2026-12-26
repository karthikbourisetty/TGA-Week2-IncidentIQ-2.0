# Payments API connection pool exhaustion — INC-128

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-128

## Original Week 1 record
- Incident ID: INC-128
- Date: 2026-10-22
- Application: Payments API
- Severity: P2
- Recorded root cause: Connection pool
- Recovery minutes: 32

## Synthetic incident summary
Payment API returned intermittent service errors. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Request traces showed long database connection hold times. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Connection pool. In this fictional investigation, slow queries occupied API pool connections.

## Synthetic mitigation and recovery
Reduced noncritical requests and coordinated query review with database operations. Connection wait and request latency stabilized. The original record reports 32 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Add query timeout and pool hold-time monitoring. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-128
- Application: APP-PAY
- Component: CMP-PAY-POOL
- Root cause: RC-CONNECTION-POOL
- Team: TEAM-PAYMENTS
- Runbook: RB-PAY-001
- Policies: POL-ESCALATION, POL-RCA
