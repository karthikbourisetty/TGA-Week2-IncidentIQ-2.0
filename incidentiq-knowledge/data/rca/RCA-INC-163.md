# Oracle database blocking — INC-163

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-163

## Original Week 1 record
- Incident ID: INC-163
- Date: 2026-11-11
- Application: Oracle
- Severity: P2
- Recorded root cause: Database blocking
- Recovery minutes: 46

## Synthetic incident summary
Database requests queued behind a hot row. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Wait diagnostics identified repeated contention on the same payment record. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Database blocking. In this fictional investigation, concurrent updates targeted a hot record.

## Synthetic mitigation and recovery
Worked with the application owner to serialize the competing updates. Lock contention and failed transaction retries subsided. The original record reports 46 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Review hot-key access patterns and retry backoff. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-163
- Application: APP-ORA
- Component: CMP-ORA-DB
- Root cause: RC-DATABASE-BLOCKING
- Team: TEAM-DATABASE
- Runbook: RB-ORA-001
- Policies: POL-ESCALATION, POL-RCA
