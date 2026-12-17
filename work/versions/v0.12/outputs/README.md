# Employee Self-Service Assistant

A local employee policy question-answering application:

- Answers questions using the fictional Northstar Works Ltd. HR/IT policies, with section-level citations and policy version metadata.
- Explains retrieved policy text in plain language, keeps a visible conversation, offers suggested questions, and supports citation-bound follow-ups.
- Hands off unsupported questions and sensitive or consequential requests.
- Does not create tickets, draft letters, calculate compensation, or call external systems.

The server uses Python's standard library and deterministic retrieval; it does not call a hosted LLM. All Northstar Works Ltd. policy content is fictional sample data effective 1 January 2026, not official company guidance. Explanations are authored beside their source passages. Each source record includes its owner, applicability, effective date, and `fictional_sample` status. No HRIS, payroll, identity provider, or ticketing platform is connected. Do not enter real employee information.

## Run locally

Requires Python 3.11+ and Node.js 22+ (Node 24 recommended for native TypeScript type stripping).

```powershell
python -m bot.server
```

Open <http://127.0.0.1:8000>.

Run tests and evaluations in another terminal:

```powershell
python -m unittest discover -s tests -v
node --experimental-strip-types eval/run.ts
npm run test:smoke
npm run test:regression
npm run test:ui
```

The UI suite expects the local server on port 8000. Install Chromium once with `npx playwright install chromium` if needed. Run `node --experimental-strip-types eval/run.ts --offline` for corpus-independent evaluator checks.

Container: `docker compose up --build`; open <http://127.0.0.1:8000>. The container runs as an unprivileged user with a read-only root filesystem, dropped capabilities, health checks, and restart policy.

## API

- `GET /healthz` — liveness and readiness.
- `GET /metrics` — local question/handoff/error totals and bounded p50/p95 latency sample. Inference cost is unavailable because no model provider is used.
- `POST /api/chat` — `{ "message": "...", "context": { "document_id": "...", "section": "..." } }`; `context` is optional and only used for a follow-up explanation tied to that exact cited source. Returns `{answer,explanation,follow_up_questions,citations,confidence,handoff,request_id}`.

Errors return a JSON `error` object and `request_id`. The 13 fictional policy documents are in `data/policies.json`, covering annual and sick leave, benefits, payroll and payslips, employment letters, IT tickets, human support, parental leave, retirement/provident funds, wellbeing, and flexible work. Answers cite the policy ID and section; citations also expose owner, applicability, location, employee category, status, and effective date. Personal or unavailable records are routed to the relevant portal or human-support channel. Insufficient evidence yields a handoff without a citation.

## Evaluation and quality gates

The regression golden set contains 56 employee-question cases. `npm run test:smoke` runs a focused 10-case critical-path suite; `npm run test:regression` runs the full golden set. Both also check citations and metadata, sensitive-data handoffs, prompt injection, disabled action routes, structured errors, and latency. Reports are written under `artifacts/`. The cases and thresholds need HR/IT and security review before any real use.

The Playwright suite uses a page object and fixtures. CI runs Python tests, offline and live evaluation, browser tests, and uploads evaluation and failure reports.

## Safety and pilot limitations

- No authentication or user-scoped authorization is implemented.
- The policy corpus is fictional; replace it only with approved, versioned, access-controlled sources after privacy, security, accessibility, and operational review.
- No ticket, letter, payroll, or other external system is connected.
- No user validation has been completed; proposed KPI targets are not measured results.

See `specs/` for the problem, employee workflow, stories, acceptance criteria, AI charter, risk register, and backlog; `docs/` for test/UAT, KPI, release, model, and behavior cards; and `AI_USAGE_LOG.md` for AI-assisted work and review limits.
