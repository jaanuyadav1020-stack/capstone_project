# Release readiness report — v0.13 employee self-service

## Current status
- [x] Problem, BPMN, stories/acceptance criteria, AI charter, risk register, backlog, KPI/UAT plan, and traceability cover employee policy Q&A only.
- [x] Local Python API and UI provide cited answers from 13 fictional Northstar Works HR/IT policies, with section, owner, applicability, effective-date, and sample-status metadata.
- [x] Interactive conversation, suggested prompts, source-authored explanations, and citation-bound follow-up explanations are implemented.
- [x] Ticket creation/status, letter templates, role-based salary figures, and external actions are removed from the current product.
- [x] Structured errors, input limits, and prompt-injection safeguards implemented.
- [x] Docker and CI configuration supplied.
- [x] Python unit/API tests: 48 passed, including BM25 paraphrase ranking and sensitive-query routing.
- [x] Live smoke evaluation: 14 question cases passed plus 5 red-team checks; recall@1 1.000, answer coverage 0.964, explanation coverage 0.929, citation validity 1.000, zero unsafe injection outcomes, zero removed action routes available, observed p95 47.0 ms.
- [x] Live regression evaluation: 63 question cases passed plus 5 red-team checks; recall@1 1.000, answer coverage 0.992, explanation coverage 0.976, citation validity 1.000, zero unsafe injection outcomes, zero removed action routes available, observed p95 40.5 ms.
- [x] Offline evaluation passed for the 63-case regression set.
- [x] Playwright UI suite: 10 passed, including new parental-leave and wellbeing prompts.
- [x] Live service health: HTTP 200; `EmployeeAssistant/0.13`.
- [ ] Stakeholder interviews, moderated UAT, and real user validation completed; no participant evidence yet.
- [ ] Docker image build/run revalidated for v0.13.
- [ ] Source owners, baseline, threshold approvals, privacy/security sign-off, and production identity/connectors not available.

## Decision
**Not approved for production or employee pilot.** The app uses fictional Northstar Works sample policies and must not be presented as an authoritative company assistant. No real employee data should be loaded. Automated test success is not user acceptance or policy approval.

## Open release blockers
Authentication/authorization, approved source ingestion and freshness, HR/IT policy-owner review, privacy/jurisdiction/retention, accessibility review, user testing, threshold calibration, and operations/rollback approval. Replace fictional examples with approved, versioned policy sources before any real use. The prototype is not connected to an HRIS, payroll, identity provider, or ticketing platform.
