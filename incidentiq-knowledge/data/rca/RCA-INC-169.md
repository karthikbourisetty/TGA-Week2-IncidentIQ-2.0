# Spark data skew — INC-169

> SYNTHETIC ENRICHMENT. Only the six original record values below are preserved from Week 1. All narrative, evidence, impact, mitigation, and ownership details are generated for training and are not observed production facts.

Document ID: RCA-INC-169

## Original Week 1 record
- Incident ID: INC-169
- Date: 2026-11-10
- Application: Spark
- Severity: P3
- Recorded root cause: Data skew
- Recovery minutes: 38

## Synthetic incident summary
A shuffle stage ran much longer than normal. This is an illustrative scenario consistent with the recorded cause and recovery duration; the original record does not specify an outage start time, exact blast radius or customer count.

## Synthetic investigation evidence
Job diagnostics showed one partition with disproportionate input. Investigators compared the affected service with its normal behavior and checked relevant dependency health before acting.

## Recorded root cause and modeled contributing factor
Recorded classification: Data skew. In this fictional investigation, uneven key distribution caused a processing straggler.

## Synthetic mitigation and recovery
Applied an approved skew-aware processing configuration. Shuffle completion improved and record counts matched. The original record reports 38 minutes to recovery; no detailed timestamps were supplied.

## Preventive actions
Test skew handling on uneven synthetic datasets. Review the linked runbook, verify monitoring coverage and track preventive work with the fictional owning team.

## Knowledge links
- Incident: INC-169
- Application: APP-SPK
- Component: CMP-SPK-EXEC
- Root cause: RC-DATA-SKEW
- Team: TEAM-DATA
- Runbook: RB-SPK-002
- Policies: POL-ESCALATION, POL-RCA
