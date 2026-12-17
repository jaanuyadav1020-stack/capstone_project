# Stakeholder review — Employee Self-Service Assistant

## 1. Problem
Employees search scattered HR/IT sources and repeatedly ask service teams routine policy questions. Baseline and source-owner interviews are discovery gates; no stakeholder interviews or user study are represented as completed evidence in this workspace.

## 2. Proposed pilot
The assistant answers leave, payroll-routing, benefits, and IT questions from a small fictional example corpus; it cites evidence, explains passages in plain language, keeps a conversation history in the browser, and abstains when uncertain. Follow-up explanations reuse only the exact prior citation. No tickets, letters, payroll calculations, or external actions are available.

## 3. What is implemented
Local Python service; fictional example policy corpus; citations; abstention; injection refusal; structured API errors; TypeScript evaluation; Python tests; Playwright UI tests; CI report artifacts.

## 4. Controls and limits
No production documents or employee records, SSO, HRIS, payroll, or external ticket connector. No eligibility or employment decisions and no official letters are issued. Human review owns exceptions and consequential actions. Production requires privacy/security approval, identity and source permissions, retention policy, approved integrations, accessibility review, and operations sign-off.

## 5. Measures and gate
Track cited self-service resolutions, safe abstention, time saved, task completion, and latency against a measured baseline. Pilot gates: approved sources, approved thresholds, successful UAT, no open critical/high findings, runbook and rollback ready.

## 6. AI-use disclosure
AI assistance was used to draft this specification and prototype code. Synthetic policy data is used. No user or employee information was supplied. A human must review generated content, code, tests, risks, and results; this prototype is not an HR authority.

## Decision requested at steering review
Confirm MVP scope, source owners, discovery participants, pilot user cohort, target integrations, data jurisdiction/retention constraints, and accountable business/security/privacy owners.
