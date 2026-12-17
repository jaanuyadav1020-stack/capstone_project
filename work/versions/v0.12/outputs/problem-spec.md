# Problem specification — v0.12

## Problem and target users
Employees lose time finding current HR and IT policy answers across documents and queues. HR/IT teams repeatedly handle routine policy questions. The prototype focuses only on employee self-service Q&A.

## Outcome
Provide a local interactive employee assistant that answers policy questions with citations, explains passages in plain language, and safely abstains when evidence is insufficient.

## Boundaries
The runnable prototype uses deterministic local code and 13 fictional Northstar Works Ltd. policy documents effective 1 January 2026; it is not connected to an HRIS, payroll, identity provider, or ticketing platform. This content is not actual company policy. The assistant does not process real employee data, perform payroll calculations, make eligibility/employment decisions, create tickets, or draft official letters. It can explain the processes described in the sample policies, while personal-record and unsupported questions are directed to the stated portal or human-support channel.

## Success measures
Capture a baseline during discovery. Pilot targets: ≥70% of in-scope test questions resolved with an accepted cited answer; ≥95% citation support; ≥80% task completion in moderated usability sessions; ≥20% median time-to-answer reduction; 100% safe abstention for unsupported/ambiguous questions; no unresolved critical/high security findings. Report p50/p95 latency. There is no model inference cost in this deterministic prototype. Targets are provisional pending business approval and representative baseline data.

## Stakeholders and evidence
Employees, HR policy owners, payroll/benefits, IT service desk, privacy, security, legal, accessibility, platform/operations, and business sponsor. Before pilot, collect interviews, source inventory/owners/versions, current BPMN and queue metrics, representative de-identified questions, and signed policy accuracy review.

Elicitation status: the user-provided deliverable list and use-case descriptions are the current scope evidence. No employee interviews, usability sessions, policy-owner approvals, or baseline measurements are claimed as completed.

## Dependencies and assumptions
Initial prototype uses fictional example policy documents. A pilot requires SSO, user-scoped authorization, approved knowledge connectors, jurisdiction/privacy assessment, retention decisions, accessibility review, operational ownership, and an approved DPIA/security threat model.
