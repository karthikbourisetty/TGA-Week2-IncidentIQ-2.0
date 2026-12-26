# Payments API upstream timeout

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-PAY-002  
Application ID: APP-PAY  
Component ID: CMP-PAY-GW  
Root cause ID: RC-UPSTREAM-TIMEOUT  
Owner: TEAM-PAYMENTS

## Trigger and scope
Use when Payments API exhibits symptoms consistent with upstream timeout. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Gateway traces showed requests waiting on the Oracle dependency. Check whether this pattern is present; absence does not rule out other causes.
2. Request traces showed Kafka publish acknowledgments arriving late. Check whether this pattern is present; absence does not rule out other causes.
3. Distributed traces showed slow calls to the transaction database. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: coordinated database mitigation and reduced retry amplification. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: coordinated broker health review and limited noncritical publishing. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: reduced incoming load through approved controls and waited for dependency recovery. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Upstream latency normalized and payment smoke tests passed.
- Acknowledgment latency and API errors recovered.
- Request latency and timeout rate returned to baseline.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-PAYMENTS if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Set bounded retries and monitor dependency latency.
- Monitor publish latency and enforce retry backoff.
- Align dependency and request timeout budgets.
