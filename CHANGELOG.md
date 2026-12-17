# Work log

## v0.1 — Problem and delivery specification
- Captured scope, actors, user journeys, BPMN flows, requirements, AI behavior, risks, metrics, and phased acceptance gates.

## v0.2 — Python chatbot MVP
- Added a standard-library Python HTTP chatbot with local document retrieval, citations, abstention, injection defenses, and approval-gated ticket creation.

## v0.3 — TypeScript evaluation and QA assets
- Added a TypeScript evaluation runner, golden cases, security scenarios, UI/API test plan, CI workflow, and release readiness artifacts.

## v0.4 — Local verification and release status
- Python unit tests: 6 passed. TypeScript offline evaluator: passed; report in `artifacts/eval-offline.md`.
- Live API, Playwright, and Docker execution could not run in this managed shell (loopback timeouts, Playwright not installed, Docker daemon unavailable); retained as CI/release gates.

## v0.5 — Three People Operations workspaces
- Extended the problem statement, acceptance criteria, BPMN, risk register, agent charter, backlog, KPI/UAT plan, and traceability for employee self-service, HR/IT agent copilot, and recruiting.
- Added mode-scoped synthetic knowledge sources, extractive copilot summaries, unsent reply drafts, unfilled letter templates, and confirmation/idempotency-gated ticket and interview requests.
- Added API, unit, evaluation, and Playwright coverage; updated the local workbench and run instructions.
- No stakeholder interviews, UAT, production integrations, applicant screening, email sending, or calendar scheduling are claimed or implemented.

## v0.6 — Employee self-service only
- Removed copilot and recruiting UI, API routes, retrieval data, evaluation cases, and tests from the current product.
- Retained employee HR/IT policy answers, safe handoff, ticket request/status, and placeholder-only letter templates.
- Kept v0.5 as an immutable historical snapshot; current code and documentation describe only employee self-service.

## v0.6.1 — Validation alignment
- Updated Playwright locators to match the employee-only UI and use the accessible assistant button name.
- Generated a unique idempotency key for each live evaluation run so ticket-creation checks remain repeatable.
- Revalidated Python tests, live evaluation, and Playwright coverage.

## v0.7 — Company policies and role-based payroll demo
- Added synthetic workplace, expense, payroll calendar, payslip, deduction, and overtime guidance.
- Added fictional monthly pay bands and allowances for Associate, Engineer, and Manager, using demo credits only.
- Added optional job-role selection and retrieval filtering; missing/mismatched role queries request clarification without returning role-specific facts.
- Added unit, API, evaluation, and Playwright coverage for role scoping and new policy sources.
- Updated specifications, risk assessment, test/UAT plans, README, model/behavior cards, and AI-usage log.
- Validation passed: 17 Python/API tests, 5 Playwright tests, and 14 live evaluation cases (all configured thresholds met).

## v0.8 — Employee policy Q&A only
- Restored the simple employee policy Q&A behavior from the v0.2 runnable baseline while retaining the current specification, evaluation, and usage-log assets.
- Removed role-based compensation examples, local ticket creation/status, and letter/certificate template features and routes.
- Returned the knowledge corpus to fictional leave, payroll-support, benefits, and IT examples; the UI clearly states that they are not official policy.
- Added compensation-question handoff and phrase-overlap ranking to prevent invented payroll facts and improve specific policy retrieval.
- Expanded Python/API, evaluation, and Playwright coverage for citations, abstention, sensitive questions, injection, validation, and removed routes.
- Validation passed: 17 Python/API tests, 6 Playwright tests, and 8 live evaluation cases (all configured thresholds met).

## v0.8.1 — Concise policy notice
- Replaced the long UI warning with a shorter example-policy and privacy notice.
- Updated the UI test; all 6 Playwright tests passed.

## v0.8.2 — Remove UI notice
- Removed the policy notice from the page while keeping example titles and source citations visible.
- Updated the UI test; all 6 Playwright tests passed.

## v0.9 — Interactive policy explanations
- Added a persistent in-page conversation, suggested policy questions, assistant explanations, and source-specific follow-up buttons.
- Added manually authored plain-language explanations and follow-up prompts alongside each fictional source passage.
- Added citation-bound follow-up context; unknown or absent prior citations cause abstention.
- Expanded unit, API, evaluation, and browser coverage for explanations, follow-up grounding, and multi-turn interaction.
- Validation passed: 23 Python/API tests, 7 Playwright tests, and 9 live evaluation cases plus a citation-bound follow-up (all configured thresholds met).

## v0.10 — Northstar Works sample policy corpus
- Replaced the prior short examples with the seven user-provided fictional policies for leave, sickness, benefits, payroll, employment letters, IT tickets, and human escalation.
- Preserved policy IDs, section-level citations, owners, applicability, effective date, and fictional-sample status in the local corpus and citation metadata.
- Added policy-specific safe routing for personal leave status, individual benefit coverage, payroll questions, custom letter requests, and ticket-submission requests; the assistant remains policy-only and does not create tickets or letters.
- Expanded the golden evaluation set and unit/API/browser tests to cover the supplied sample questions and required referral behavior.
- No real company or employee data, LLM, HRIS, payroll connector, or ticketing integration was added.
- Validation passed: 33 Python/API tests, 9 Playwright tests, offline evaluation, and 24 live evaluation cases plus 5 red-team checks; retrieval recall 1.000, citation validity 1.000, answer coverage 0.979, explanation coverage 1.000, and p95 latency 94.3 ms.

## v0.11 — Additional fictional employee policies
- Added six Northstar Works sample policies for maternity/parental leave, partner/adoption leave, retirement/provident funds, organizational benefits, wellbeing, and flexible work.
- Added section-grounded explanations, citations with location and employee-category metadata, safe personal-question routing, and policy-topic quick prompts.
- Added evaluation coverage for the newly supplied scenarios and safety boundaries.

## v0.12 — Smoke and regression quality gates
- Added 56 golden employee-question regression cases and a separate 10-case smoke suite, with named npm commands and CI execution.
- Added multi-section citation validation and metadata checks to the live/offline evaluator; reports identify their selected suite.
- Fixed routing for individual benefit reimbursements, parental return-to-work planning, and individualized retirement tax advice.
- Added a browser check for the new policy prompts and made citation assertions target the latest assistant turn.
- Validation passed: 46 Python/API tests, 10 Playwright tests, 10 smoke cases plus 5 red-team checks, 56 regression cases plus 5 red-team checks, and offline evaluation. Regression recall@1 1.000, answer coverage 0.991, explanation coverage 0.991, citation validity 1.000, and p95 latency 18.5 ms.

## v0.13 — Local extractive RAG
- Replaced basic token-overlap ranking with section-level BM25 retrieval, phrase/title boosts, and bounded policy-specific synonym normalization.
- Added top-three evidence ranking while keeping response content extractive, source-authored, citation-grounded, and independent of hosted LLM or embedding services.
- Improved paraphrase handling and routed wage statements, low-pay deposits, doctor notes, benefit claims, and personal pension-account questions to the relevant policy sections or safe handoffs.
- Expanded the golden set to 63 cases and smoke suite to 14 cases; added direct BM25 ranking and safe-routing tests.
- Validation passed: 48 Python/API tests, 10 Playwright tests, 14 smoke cases plus 5 red-team checks, 63 regression cases plus 5 red-team checks, and offline evaluation. Regression recall@1 1.000, answer coverage 0.992, explanation coverage 0.976, citation validity 1.000, and p95 latency 40.5 ms.
