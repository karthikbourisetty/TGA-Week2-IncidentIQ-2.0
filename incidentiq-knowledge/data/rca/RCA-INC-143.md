# Payments API connection pool exhaustion — INC-143

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-143

## Original Week 1 record
- Incident ID: INC-143
- Date: 2026-11-01
- Application: Payments API
- Severity: P1
- Recorded root cause: Connection pool
- Recovery minutes: 33

## Synthetic incident summary
Requests queued despite healthy gateway connectivity. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
API telemetry showed connection acquisition failures. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Connection pool. In this fictional investigation, a simulated connection-return defect exhausted available pool slots.

## Synthetic mitigation and recovery
Rolled back the affected client release under change control. The pool regained idle connections and payment checks passed. The original record reports 33 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Add client lifecycle regression tests. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-143
- Application: APP-PAY
- Component: CMP-PAY-POOL
- Root cause: RC-CONNECTION-POOL
- Team: TEAM-PAYMENTS
- Runbook: RB-PAY-001
- Policies: POL-ESCALATION, POL-RCA
