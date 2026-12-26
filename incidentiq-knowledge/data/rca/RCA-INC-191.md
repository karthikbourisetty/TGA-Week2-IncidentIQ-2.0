# Oracle connection pool exhaustion — INC-191

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-191

## Original Week 1 record
- Incident ID: INC-191
- Date: 2026-11-29
- Application: Oracle
- Severity: P3
- Recorded root cause: Connection pool
- Recovery minutes: 69

## Synthetic incident summary
Oracle-facing clients reported connection timeouts. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Pool traces showed connections held after request completion. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Connection pool. In this fictional investigation, a simulated client lifecycle defect delayed connection return.

## Synthetic mitigation and recovery
Coordinated rollback of the affected client configuration. Connection return rate recovered and timeout errors stopped. The original record reports 69 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Add connection lifecycle tests and leak detection. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-191
- Application: APP-ORA
- Component: CMP-ORA-POOL
- Root cause: RC-CONNECTION-POOL
- Team: TEAM-DATABASE
- Runbook: RB-ORA-002
- Policies: POL-ESCALATION, POL-RCA
