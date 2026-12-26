# Spark executor memory issues — INC-114

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-114

## Original Week 1 record
- Incident ID: INC-114
- Date: 2026-10-13
- Application: Spark
- Severity: P2
- Recorded root cause: Executor memory
- Recovery minutes: 40

## Synthetic incident summary
Spark tasks retried after executor memory pressure. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Job diagnostics showed executor losses and high garbage collection time. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Executor memory. In this fictional investigation, a large partition exceeded available executor memory.

## Synthetic mitigation and recovery
Reduced partition size and replayed only the affected batch with approval. Executor stability and output reconciliation checks passed. The original record reports 40 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Monitor partition sizes and memory utilization. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-114
- Application: APP-SPK
- Component: CMP-SPK-EXEC
- Root cause: RC-EXECUTOR-MEMORY
- Team: TEAM-DATA
- Runbook: RB-SPK-001
- Policies: POL-ESCALATION, POL-RCA
