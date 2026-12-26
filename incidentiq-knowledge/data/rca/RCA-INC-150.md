# Payments API connection pool exhaustion — INC-150

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-150

## Original Week 1 record
- Incident ID: INC-150
- Date: 2026-11-03
- Application: Payments API
- Severity: P1
- Recorded root cause: Connection pool
- Recovery minutes: 40

## Synthetic incident summary
Payment requests timed out acquiring database connections. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
API pool wait and in-use connection metrics rose together. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Connection pool. In this fictional investigation, concurrent payment requests saturated the API pool.

## Synthetic mitigation and recovery
Applied approved request throttling and restored available connections. API error rate and acquisition wait time recovered. The original record reports 40 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Alert on pool utilization and request concurrency. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-150
- Application: APP-PAY
- Component: CMP-PAY-POOL
- Root cause: RC-CONNECTION-POOL
- Team: TEAM-PAYMENTS
- Runbook: RB-PAY-001
- Policies: POL-ESCALATION, POL-RCA
