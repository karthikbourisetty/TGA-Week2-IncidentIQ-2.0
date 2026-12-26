# Payments API upstream timeout — INC-175

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-175

## Original Week 1 record
- Incident ID: INC-175
- Date: 2026-11-18
- Application: Payments API
- Severity: P3
- Recorded root cause: Upstream timeout
- Recovery minutes: 36

## Synthetic incident summary
Intermittent requests exceeded their deadline. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Distributed traces showed slow calls to the transaction database. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Upstream timeout. In this fictional investigation, dependency latency increased during a workload burst.

## Synthetic mitigation and recovery
Reduced incoming load through approved controls and waited for dependency recovery. Request latency and timeout rate returned to baseline. The original record reports 36 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Align dependency and request timeout budgets. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-175
- Application: APP-PAY
- Component: CMP-PAY-GW
- Root cause: RC-UPSTREAM-TIMEOUT
- Team: TEAM-PAYMENTS
- Runbook: RB-PAY-002
- Policies: POL-ESCALATION, POL-RCA
