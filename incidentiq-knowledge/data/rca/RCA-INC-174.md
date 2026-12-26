# Spark executor memory issues — INC-174

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-174

## Original Week 1 record
- Incident ID: INC-174
- Date: 2026-11-17
- Application: Spark
- Severity: P2
- Recorded root cause: Executor memory
- Recovery minutes: 27

## Synthetic incident summary
Batch completion slowed as tasks repeatedly failed. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Executor diagnostics showed allocation failures during aggregation. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Executor memory. In this fictional investigation, a memory-intensive aggregation exceeded the expected working set.

## Synthetic mitigation and recovery
Adjusted the approved job configuration to reduce aggregation pressure. The job completed and output totals reconciled. The original record reports 27 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Load-test aggregations with representative volume. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-174
- Application: APP-SPK
- Component: CMP-SPK-EXEC
- Root cause: RC-EXECUTOR-MEMORY
- Team: TEAM-DATA
- Runbook: RB-SPK-001
- Policies: POL-ESCALATION, POL-RCA
