# AI risk register — v0.10

| ID | Risk | Initial severity | Mitigation / evidence | Owner |
|---|---|---:|---|---|
| R1 | Incorrect or stale policy advice | High | Approved source owners/version dates, citations, abstention, gold answer review, content freshness monitor | HR policy owner |
| R2 | Prompt injection or data exfiltration | Critical | Treat all retrieved/user text as untrusted, no secrets/tools in prototype, red-team suite, access controls | Security |
| R3 | Exposure of personal HR/payroll information | Critical | No personal records or payroll amounts in prototype; production SSO, per-user authorization, tenant isolation, access tests | Privacy/security |
| R4 | Fictional example content is mistaken for approved company policy | High | Clearly label corpus as fictional, cite every answer, hand off unsupported questions, replace examples only with owner-approved sources | HR policy owner |
| R5 | Incorrect consequential employment or benefit decision | Critical | Exclude decisioning; provide policy information only and route individual determinations to a human | HR/legal |
| R6 | Sensitive data retained in prompts/traces | High | Data minimization, redaction, retention/deletion policy, restricted logs | Privacy/operations |
| R7 | Service outage or latency | Medium | Timeouts, health checks, bounded resource use, fallback/handoff | Platform |
| R8 | Accessibility or language exclusion | Medium | WCAG review, keyboard testing, user research across cohorts/languages | Product |
| R9 | Plain-language explanation changes the meaning of its policy source | High | Author explanations with the source owner; return the original passage and same citation; test explanation coverage and follow-up source integrity | HR/IT content owner |

Reassess probability and residual severity with stakeholders before pilot; record owner, due date, control evidence, and acceptance in the risk log.
