# Airflow scheduler delay — INC-117

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-117

## Original Week 1 record
- Incident ID: INC-117
- Date: 2026-10-16
- Application: Airflow
- Severity: P1
- Recorded root cause: Scheduler delay
- Recovery minutes: 28

## Synthetic incident summary
Ready tasks accumulated without starting. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Scheduler metrics showed elevated metadata query latency. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Scheduler delay. In this fictional investigation, a burst of scheduler metadata requests increased scheduling latency.

## Synthetic mitigation and recovery
Reduced competing scheduler workload and confirmed metadata health. Ready task backlog declined and scheduling resumed. The original record reports 28 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Track metadata database latency and scheduler utilization. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-117
- Application: APP-AF
- Component: CMP-AF-SCHED
- Root cause: RC-SCHEDULER-DELAY
- Team: TEAM-ORCHESTRATION
- Runbook: RB-AF-001
- Policies: POL-ESCALATION, POL-RCA
