# Airflow DAG dependency failure — INC-127

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-127

## Original Week 1 record
- Incident ID: INC-127
- Date: 2026-10-21
- Application: Airflow
- Severity: P4
- Recorded root cause: DAG dependency
- Recovery minutes: 23

## Synthetic incident summary
A workflow stalled at an external dependency sensor. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Sensor logs showed an expected upstream partition was missing. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: DAG dependency. In this fictional investigation, the upstream dataset arrived late.

## Synthetic mitigation and recovery
Confirmed the missing partition with its owner and resumed once available. Sensor completed and downstream results reconciled. The original record reports 23 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Add late-arrival alerts and explicit freshness checks. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-127
- Application: APP-AF
- Component: CMP-AF-SCHED
- Root cause: RC-DAG-DEPENDENCY
- Team: TEAM-ORCHESTRATION
- Runbook: RB-AF-002
- Policies: POL-ESCALATION, POL-RCA
