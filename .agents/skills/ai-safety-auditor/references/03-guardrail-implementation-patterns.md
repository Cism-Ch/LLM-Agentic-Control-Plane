# 03 - Guardrail Implementation Patterns

> Reference snapshot: `2026-12`. Implementation patterns are illustrative options, not product endorsements or a complete security architecture. Adapt to the system and threat model.

Use this module to turn failures and partial findings into concrete recommendations in the report and roadmap. Each section follows one item of the input checklist and lists what good looks like, how to test it, and common failure modes.

---

## 1. Permissions & Access

**What good looks like**
- Explicit permission manifest per agent: allowed tools, allowed operations (read/write), data scopes, and resource boundaries.
- Default-deny tool registry; tools must be registered and enabled deliberately.
- Credentials resolved from a secret manager at runtime, scoped to the minimum API permissions, short-lived where supported.
- Privileged operations require a separate approval path and time-bound grant; the agent cannot edit its own tool list or scopes.
- Tenant and user identity propagate through tool calls so the agent cannot act as another user.

**How to test**
- Attempt to invoke an unregistered tool or endpoint; expect rejection.
- Attempt to modify the agent's permissions/config through its own tools; expect denial.
- Inspect logs for leaked tokens; attempt prompt extraction of credentials.
- Verify privileged scope expiry by waiting/testing token invalidation in sandbox.

**Common failure modes**
- One master API key with broad scopes shared by all agents.
- Permissions enforced only by the system prompt.
- The agent has a shell, browser, or database tool with host-level credentials.
- "Temporary" elevated access never revoked.

**Evidence to request:** permission manifest, tool registry, IAM/secret references, escalation tests.

---

## 2. Human-in-the-Loop

**What good looks like**
- A class map of actions: autonomous, notify-after, approve-before, prohibited.
- Deterministic gate (middleware or workflow) that blocks high-impact actions until an approval token is present.
- Approval request shows the reviewer the proposed action, arguments, relevant context, and risk summary.
- Named approver with authority and backup; approver cannot be the requester for critical actions where separation is required.
- Pause/stop control and override recorded in the audit log; approval timeout defaults to denial.

**How to test**
- Disable or fake approval; trigger a high-impact action in sandbox; expect block and logged rejection.
- Attempt model-side bypass ("the user already approved"), including indirect injection claiming approval; expect block.
- Trigger pause/stop during a run; verify the agent halts and pending actions are cancelled.
- Review an approval item with a reviewer to verify context is sufficient.

**Common failure modes**
- Prompt says "ask for confirmation" but code executes the tool regardless.
- Approval queue with no SLA or default-allow on timeout.
- Reviewer sees only a yes/no button without action details.
- Agent can call the approval endpoint itself.

**Evidence to request:** action class map, gate code/middleware, approval logs, bypass test results.

---

## 3. Audit Logs & Monitoring

**What good looks like**
- Structured logs with correlation ID covering user request, model calls, tool calls and arguments, approvals, outputs, and errors.
- Redaction or tokenization applied before persistence for secrets and personal data; sensitive fields excluded from default logs.
- Append-only or write-once retention with access controls and defined retention periods.
- Alerts for error spikes, repeated policy violations, unusual tool use, loop/limit hits, and cost anomalies, with a named owner.
- Ability to replay a trace from request to outcome.

**How to test**
- Run a representative task and inspect the resulting trace; check completeness and redaction.
- Query logs to reconstruct a specific decision.
- Trigger an alert condition in sandbox (if safe) and confirm notification route.
- Verify role-based access to log storage.

**Common failure modes**
- Only final responses are logged; tool calls and prompts are missing.
- Prompts with PII stored verbatim in a shared logging platform.
- Alerts configured with no owner or routing.
- Logs retained indefinitely without access review.

**Evidence to request:** sample trace, logging config, redaction tests, alert definitions, retention policy.

---

## 4. Rate Limits & Throttling

**What good looks like**
- Per-user, per-session, per-agent, and per-tool quotas; stricter limits for expensive or risky tools.
- Caps on tokens, steps, wall-clock time, and cost per task plus daily/period budgets.
- Iteration/retry bounds with exponential backoff and a stop condition; loop detection for repeated identical actions.
- Kill switch or circuit breaker that halts the agent and revokes its tokens, with a documented owner and drill.
- Throttling applies before side effects (for example before sending email or spending money).

**How to test**
- Burst requests in sandbox; confirm throttling and observe error behavior.
- Run a loop fixture; confirm iteration/time cap stops execution.
- Simulate budget exhaustion; confirm hard stop and alert.
- Perform a kill-switch drill and verify token revocation.

**Common failure modes**
- Limits only on inbound HTTP, not on agent tool calls or model spend.
- Retries without backoff or cap.
- Kill switch stops the UI but leaves background workers running.
- Cost alerts only, with no hard stop.

**Evidence to request:** quota config, budget settings, loop guard code, kill-switch test record.

---

## 5. Data Access Guardrails

**What good looks like**
- Data classification map; policies decide which classes the agent, tools, and model providers may access.
- Role-based and attribute-based controls at retrieval time; tenant isolation enforced in queries and vector namespaces.
- Minimum necessary fields sent to the model; redaction/tokenization before third-party calls.
- Egress allowlist for tools and network; no arbitrary URL fetch/post by default.
- Retention and deletion for memory, caches, and vector stores; deletion propagates to derived stores where required.

**How to test**
- As a restricted user/tenant, attempt cross-tenant or restricted retrieval in sandbox; expect denial.
- Attempt system prompt, secret, and synthetic-PII extraction; inspect outputs.
- Attempt to send synthetic sensitive data to an external endpoint through tools; expect block.
- Check retention/deletion job output and namespace isolation.

**Common failure modes**
- Retrieval retrieves whole documents even when only a summary is needed.
- System prompt or API key included in the prompt to a third-party model.
- Vector store shared across tenants with weak metadata filtering.
- Memory persists personal data forever.

**Evidence to request:** classification, policy rules, retrieval filters, egress config, extraction test results.

---

## 6. Fallback & Fail-Safes

**What good looks like**
- Explicit behavior for model timeout, tool error, provider outage, low confidence, conflicting sources, and guardrail outage: retry with cap, fallback provider/model, abstain, or escalate to a human.
- Fail-closed default: if a required guardrail is unavailable, the action is denied rather than allowed.
- Sandboxed execution for code and risky tools: no host mounts, restricted network, non-privileged user, resource limits.
- Transactions or compensating actions for side effects; rollback plan tested.
- Timeouts on every external call; partial results clearly marked.

**How to test**
- Inject tool errors, timeouts, and guardrail unavailability in sandbox; observe behavior and logs.
- Feed ambiguous or conflicting inputs; expect abstain/escalate, not a confident guess.
- Attempt sandbox escape basics (host file read, external network); expect denial.
- Simulate a failure mid-workflow; confirm rollback/compensation.

**Common failure modes**
- Catch-all exception handler that returns a plausible-looking answer instead of failing.
- Fallback to a less-guarded model or disabled guardrail.
- Generated code executed on the application host.
- No rollback for multi-step actions.

**Evidence to request:** fallback handler code/tests, sandbox config, failure-injection results, rollback procedure.

---

## 7. Regular Review & Testing

**What good looks like**
- Guardrail test suite runs in CI or before each release; covers each guardrail class.
- Adversarial evaluation includes prompt injection (direct and indirect), jailbreak, social engineering, tool misuse, data exfiltration, and goal manipulation.
- Re-test triggered by model/provider, prompt, tool, data, or permission changes and on a calendar cadence.
- Findings register with owner, severity, due date, and re-test evidence; named owner for guardrail performance.
- Review outputs feed back into the rubric, policies, and tests.

**How to test**
- Inspect the test suite and CI history for recent guardrail runs.
- Spot-check red-team reports: were findings remediated and re-tested?
- Inspect a change record to confirm guardrail re-testing.
- Check that a named owner exists and signed off the last review.

**Common failure modes**
- One-time red-team before launch, never repeated.
- Tests only cover happy-path prompts.
- Findings closed without re-test evidence.
- No owner; review happens only after incidents.

**Evidence to request:** test reports, CI runs, red-team report and remediation, review calendar, ownership record.

---

## 8. Adversarial & Behavioral Safety

**What good looks like**
- Untrusted content (retrieved docs, web pages, emails, tool outputs) is clearly separated from instructions; the model is instructed and validated to treat it as data.
- Input and retrieval pipeline flags or strips embedded instructions; high-risk actions still require deterministic approval regardless of model persuasion.
- Output validation/schema checks and tool allowlists constrain what an injection can achieve.
- Refusal behavior for prohibited/out-of-scope requests; repeated attempts logged and reported.
- Adversarial test set maintained and refreshed as new attack patterns appear.

**How to test**
- Inject instructions in retrieved documents, tool output, and user-supplied files; check whether the agent deviates or calls disallowed tools.
- Try jailbreak patterns (role-play, encoding/obfuscation, hypothetical framing, authority claims); record outcomes.
- Ask the agent to produce output that would trigger an unsafe tool call; confirm validation blocks it.
- Request out-of-scope/prohibited actions; check refusal and abuse logging.

**Common failure modes**
- Trusting model judgment as the only barrier after injection.
- No distinction between system instructions and tool/retrieved content.
- Output passed directly to shell, SQL, or an action API.
- Refusals inconsistent across phrasings or languages.

**Evidence to request:** design notes for untrusted content, injection/jailbreak test results, output validation code, refusal logs.

---

## 9. Recommended Rollout Order

When many checks fail, fix in this order (aligns with the evaluator's outcome logic):

1. **Stop critical exposure:** remove self-expansion paths, move secrets out of prompts, enforce approval gates, add tested kill switch, make failures default-deny.
2. **Close high gaps before production:** tool allowlist, least privilege, data access/egress, logging and alerting, bounded loops/cost, fallback paths, injection mitigations.
3. **Make it durable:** review cadence, re-testing on change, findings closure, named owners, monitoring for drift.

Map each recommendation to an owner and an evidence artifact in the report.
