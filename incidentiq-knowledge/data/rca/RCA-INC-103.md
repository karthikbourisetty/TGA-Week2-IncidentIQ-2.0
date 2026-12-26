# Oracle database blocking — INC-103

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-103

## Original Week 1 record
- Incident ID: INC-103
- Date: 2026-10-07
- Application: Oracle
- Severity: P1
- Recorded root cause: Database blocking
- Recovery minutes: 59

## Synthetic incident summary
Interactive queries slowed while active sessions accumulated. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Blocking session details showed a batch update holding locks longer than usual. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Database blocking. In this fictional investigation, a batch update overlapped peak transaction processing.

## Synthetic mitigation and recovery
Paused the competing batch activity after owner approval and allowed transactions to finish. Blocked-session count normalized and queued queries completed. The original record reports 59 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Schedule competing batch work outside peak load. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-103
- Application: APP-ORA
- Component: CMP-ORA-DB
- Root cause: RC-DATABASE-BLOCKING
- Team: TEAM-DATABASE
- Runbook: RB-ORA-001
- Policies: POL-ESCALATION, POL-RCA
