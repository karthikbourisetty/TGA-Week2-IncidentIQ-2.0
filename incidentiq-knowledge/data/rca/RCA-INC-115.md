# Payments API upstream timeout — INC-115

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-115

## Original Week 1 record
- Incident ID: INC-115
- Date: 2026-10-14
- Application: Payments API
- Severity: P1
- Recorded root cause: Upstream timeout
- Recovery minutes: 49

## Synthetic incident summary
Payment requests displayed elevated response latency. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Gateway traces showed requests waiting on the Oracle dependency. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Upstream timeout. In this fictional investigation, a slow upstream database call exceeded the request deadline.

## Synthetic mitigation and recovery
Coordinated database mitigation and reduced retry amplification. Upstream latency normalized and payment smoke tests passed. The original record reports 49 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Set bounded retries and monitor dependency latency. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-115
- Application: APP-PAY
- Component: CMP-PAY-GW
- Root cause: RC-UPSTREAM-TIMEOUT
- Team: TEAM-PAYMENTS
- Runbook: RB-PAY-002
- Policies: POL-ESCALATION, POL-RCA
