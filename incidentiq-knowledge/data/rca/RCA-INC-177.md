# Airflow DAG dependency failure — INC-177

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-177

## Original Week 1 record
- Incident ID: INC-177
- Date: 2026-11-20
- Application: Airflow
- Severity: P2
- Recorded root cause: DAG dependency
- Recovery minutes: 54

## Synthetic incident summary
A reporting DAG remained waiting for an upstream task. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Task states showed the upstream prerequisite had failed. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: DAG dependency. In this fictional investigation, a prerequisite task did not complete successfully.

## Synthetic mitigation and recovery
Verified upstream output and reran the failed prerequisite with owner approval. Dependent tasks completed with validated outputs. The original record reports 54 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Add upstream completion monitoring and retry checks. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-177
- Application: APP-AF
- Component: CMP-AF-SCHED
- Root cause: RC-DAG-DEPENDENCY
- Team: TEAM-ORCHESTRATION
- Runbook: RB-AF-002
- Policies: POL-ESCALATION, POL-RCA
