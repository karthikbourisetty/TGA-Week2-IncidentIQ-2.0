# Oracle connection pool exhaustion — INC-161

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-161

## Original Week 1 record
- Incident ID: INC-161
- Date: 2026-11-09
- Application: Oracle
- Severity: P2
- Recorded root cause: Connection pool
- Recovery minutes: 67

## Synthetic incident summary
Database clients intermittently failed to obtain a connection. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Client pool diagnostics showed all connections checked out. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Connection pool. In this fictional investigation, slow database sessions extended connection hold time.

## Synthetic mitigation and recovery
Reduced concurrent noncritical work and cleared idle connections through the approved procedure. Pool wait time and connection acquisition errors normalized. The original record reports 67 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Track connection hold time and cap concurrency. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-161
- Application: APP-ORA
- Component: CMP-ORA-POOL
- Root cause: RC-CONNECTION-POOL
- Team: TEAM-DATABASE
- Runbook: RB-ORA-002
- Policies: POL-ESCALATION, POL-RCA
