# Spark executor memory issues — INC-152

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-152

## Original Week 1 record
- Incident ID: INC-152
- Date: 2026-11-05
- Application: Spark
- Severity: P1
- Recorded root cause: Executor memory
- Recovery minutes: 19

## Synthetic incident summary
Spark processing fell behind expected throughput. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Executor metrics showed increased garbage collection pauses. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Executor memory. In this fictional investigation, concurrent processing tasks competed for executor memory.

## Synthetic mitigation and recovery
Reduced concurrent tasks and reran the affected partition. Task retries subsided and throughput recovered. The original record reports 19 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Tune task concurrency and alert on GC pressure. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-152
- Application: APP-SPK
- Component: CMP-SPK-EXEC
- Root cause: RC-EXECUTOR-MEMORY
- Team: TEAM-DATA
- Runbook: RB-SPK-001
- Policies: POL-ESCALATION, POL-RCA
