# Oracle database blocking

> Synthetic training runbook; not an approved real production procedure.

Document ID: RB-ORA-001  
Application ID: APP-ORA  
Component ID: CMP-ORA-DB  
Root cause ID: RC-DATABASE-BLOCKING  
Owner: TEAM-DATABASE

## Trigger and scope
Use when Oracle exhibits symptoms consistent with database blocking. Treat this as a hypothesis until verified. Establish the affected time window and confirm the component identity.

## Read-only investigation
1. Inspect alerts, logs and metrics for the affected time window; compare with baseline.
2. Check upstream/downstream health and recent approved changes.
3. Review these example evidence patterns:
1. Session wait analysis showed several sessions blocked by one transaction. Check whether this pattern is present; absence does not rule out other causes.
2. Blocking session details showed a batch update holding locks longer than usual. Check whether this pattern is present; absence does not rule out other causes.
3. Wait diagnostics identified repeated contention on the same payment record. Check whether this pattern is present; absence does not rule out other causes.

## Conditional mitigation
- If the corresponding evidence is confirmed: coordinated with the transaction owner to complete the blocking transaction. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: paused the competing batch activity after owner approval and allowed transactions to finish. (Example historical action; requires owner approval.)
- If the corresponding evidence is confirmed: worked with the application owner to serialize the competing updates. (Example historical action; requires owner approval.)
Never perform production changes automatically; use the applicable change and escalation process.

## Recovery validation
- Lock waits cleared and transaction latency returned to baseline.
- Blocked-session count normalized and queued queries completed.
- Lock contention and failed transaction retries subsided.
Confirm backlog, service health and business/output checks with the owner before declaring recovery.

## Escalation and prevention
Contact TEAM-DATABASE if impact grows, evidence is inconclusive or mitigation requires approval. Review POL-ESCALATION and POL-RCA. Prevention ideas:
- Alert on prolonged blocking and review transaction boundaries.
- Schedule competing batch work outside peak load.
- Review hot-key access patterns and retry backoff.
