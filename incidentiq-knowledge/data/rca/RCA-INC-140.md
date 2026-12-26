# Airflow DAG dependency failure — INC-140

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-140

## Original Week 1 record
- Incident ID: INC-140
- Date: 2026-10-29
- Application: Airflow
- Severity: P2
- Recorded root cause: DAG dependency
- Recovery minutes: 45

## Synthetic incident summary
A downstream task was skipped after dependency evaluation. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
DAG state showed an unexpected upstream task status. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: DAG dependency. In this fictional investigation, a synthetic dependency configuration mismatch prevented normal scheduling.

## Synthetic mitigation and recovery
Restored the approved dependency configuration and replayed the affected run. Expected task sequence and output checks passed. The original record reports 45 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Test dependency configurations in staging. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-140
- Application: APP-AF
- Component: CMP-AF-SCHED
- Root cause: RC-DAG-DEPENDENCY
- Team: TEAM-ORCHESTRATION
- Runbook: RB-AF-002
- Policies: POL-ESCALATION, POL-RCA
