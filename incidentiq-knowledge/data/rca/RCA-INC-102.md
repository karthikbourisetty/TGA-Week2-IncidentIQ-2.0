# Airflow scheduler delay — INC-102

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-102

## Original Week 1 record
- Incident ID: INC-102
- Date: 2026-10-06
- Application: Airflow
- Severity: P2
- Recorded root cause: Scheduler delay
- Recovery minutes: 27

## Synthetic incident summary
Scheduled workflows started later than expected. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Scheduler heartbeat and task queue timestamps showed delayed scheduling. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Scheduler delay. In this fictional investigation, heavy DAG parsing consumed scheduler capacity.

## Synthetic mitigation and recovery
Paused noncritical DAG parsing workload with owner approval. Scheduler heartbeat stabilized and eligible tasks began on schedule. The original record reports 27 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Monitor DAG parsing duration and queue delay. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-102
- Application: APP-AF
- Component: CMP-AF-SCHED
- Root cause: RC-SCHEDULER-DELAY
- Team: TEAM-ORCHESTRATION
- Runbook: RB-AF-001
- Policies: POL-ESCALATION, POL-RCA
