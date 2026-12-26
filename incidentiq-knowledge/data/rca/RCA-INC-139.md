# Spark data skew — INC-139

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-139

## Original Week 1 record
- Incident ID: INC-139
- Date: 2026-10-28
- Application: Spark
- Severity: P2
- Recorded root cause: Data skew
- Recovery minutes: 36

## Synthetic incident summary
Most Spark tasks completed while a few remained active. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Stage metrics showed uneven partition runtimes and shuffle sizes. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Data skew. In this fictional investigation, a dominant payment key concentrated records in one partition.

## Synthetic mitigation and recovery
Repartitioned the affected workload using an approved configuration. Task runtimes became more balanced and outputs reconciled. The original record reports 36 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Monitor partition distributions and hot keys. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-139
- Application: APP-SPK
- Component: CMP-SPK-EXEC
- Root cause: RC-DATA-SKEW
- Team: TEAM-DATA
- Runbook: RB-SPK-002
- Policies: POL-ESCALATION, POL-RCA
