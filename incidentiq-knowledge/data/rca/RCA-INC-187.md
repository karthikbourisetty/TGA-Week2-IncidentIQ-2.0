# Airflow scheduler delay — INC-187

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-187

## Original Week 1 record
- Incident ID: INC-187
- Date: 2026-11-25
- Application: Airflow
- Severity: P1
- Recorded root cause: Scheduler delay
- Recovery minutes: 49

## Synthetic incident summary
Several DAG runs missed their normal start window. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Scheduler heartbeat gaps coincided with resource pressure. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Scheduler delay. In this fictional investigation, scheduler resource contention slowed scheduling cycles.

## Synthetic mitigation and recovery
Restored available scheduler resources under the approved change process. Heartbeats and task start delays recovered. The original record reports 49 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Reserve scheduler capacity and alert on heartbeat gaps. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-187
- Application: APP-AF
- Component: CMP-AF-SCHED
- Root cause: RC-SCHEDULER-DELAY
- Team: TEAM-ORCHESTRATION
- Runbook: RB-AF-001
- Policies: POL-ESCALATION, POL-RCA
