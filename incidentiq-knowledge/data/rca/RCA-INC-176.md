# Oracle connection pool exhaustion — INC-176

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-176

## Original Week 1 record
- Incident ID: INC-176
- Date: 2026-11-19
- Application: Oracle
- Severity: P4
- Recorded root cause: Connection pool
- Recovery minutes: 68

## Synthetic incident summary
Database connection acquisition latency rose. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Pool telemetry showed pending requests rising while idle capacity fell. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Connection pool. In this fictional investigation, a burst of database requests exceeded the client pool capacity.

## Synthetic mitigation and recovery
Throttled the synthetic batch load and restored pool headroom. Pending acquisition requests drained and clients recovered. The original record reports 68 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Capacity-test connection pools under peak load. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-176
- Application: APP-ORA
- Component: CMP-ORA-POOL
- Root cause: RC-CONNECTION-POOL
- Team: TEAM-DATABASE
- Runbook: RB-ORA-002
- Policies: POL-ESCALATION, POL-RCA
