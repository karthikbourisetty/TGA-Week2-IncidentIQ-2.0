# Oracle database blocking — INC-101

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-101

## Original Week 1 record
- Incident ID: INC-101
- Date: 2026-10-05
- Application: Oracle
- Severity: P1
- Recorded root cause: Database blocking
- Recovery minutes: 41

## Synthetic incident summary
Payment transaction writes waited on locks. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Session wait analysis showed several sessions blocked by one transaction. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Database blocking. In this fictional investigation, a long-running transaction held a row lock.

## Synthetic mitigation and recovery
Coordinated with the transaction owner to complete the blocking transaction. Lock waits cleared and transaction latency returned to baseline. The original record reports 41 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Alert on prolonged blocking and review transaction boundaries. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-101
- Application: APP-ORA
- Component: CMP-ORA-DB
- Root cause: RC-DATABASE-BLOCKING
- Team: TEAM-DATABASE
- Runbook: RB-ORA-001
- Policies: POL-ESCALATION, POL-RCA
