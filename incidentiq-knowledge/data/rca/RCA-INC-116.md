# Oracle database blocking — INC-116

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-116

## Original Week 1 record
- Incident ID: INC-116
- Date: 2026-10-15
- Application: Oracle
- Severity: P4
- Recorded root cause: Database blocking
- Recovery minutes: 42

## Synthetic incident summary
Database requests queued behind a hot row. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Wait diagnostics identified repeated contention on the same payment record. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Database blocking. In this fictional investigation, concurrent updates targeted a hot record.

## Synthetic mitigation and recovery
Worked with the application owner to serialize the competing updates. Lock contention and failed transaction retries subsided. The original record reports 42 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Review hot-key access patterns and retry backoff. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-116
- Application: APP-ORA
- Component: CMP-ORA-DB
- Root cause: RC-DATABASE-BLOCKING
- Team: TEAM-DATABASE
- Runbook: RB-ORA-001
- Policies: POL-ESCALATION, POL-RCA
