# Employee Self-Service Assistant

A local employee policy question-answering application:

- Answers questions from the policy information in `knowledge_base/`, with section-level citations and policy version metadata.
- Explains retrieved policy text in plain language, keeps a visible conversation, offers suggested questions, and supports citation-bound follow-ups.
- Hands off unsupported questions and sensitive or consequential requests.
- Does not create tickets, draft letters, calculate compensation, or call external systems.

The server uses a local, dependency-free extractive RAG pipeline: policy sections are ranked with BM25 plus phrase/title boosts and a small policy-specific synonym map, then the answer is copied from the best-supported section with its authored explanation. The retriever returns up to three candidate sections but does not synthesize unsupported claims or call a hosted LLM. The included Northstar Works Ltd. policy information is an example set effective 1 January 2026, not official company guidance. No HRIS, payroll, identity provider, or ticketing platform is connected. Do not enter real employee information.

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

Errors return a JSON `error` object and `request_id`. The 13 policy documents are in `knowledge_base/` as Markdown files, one per policy category. Runtime retrieval indexes each section from these documents; `data/policies.json` remains a legacy fixture for corpus validation. Answers cite the policy ID and section; citations also expose owner, applicability, location, employee category, status, and effective date. Personal or unavailable records are routed to the relevant portal or human-support channel. Insufficient evidence yields a handoff without a citation.

## Evaluation and quality gates

The regression golden set contains 63 employee-question cases. `npm run test:smoke` runs a focused 14-case critical-path suite; `npm run test:regression` runs the full golden set. Both also check citations and metadata, sensitive-data handoffs, prompt injection, disabled action routes, structured errors, and latency. Reports are written under `artifacts/`. The cases and thresholds need HR/IT and security review before any real use.

The Playwright suite uses a page object and fixtures. CI runs Python tests, offline and live evaluation, browser tests, and uploads evaluation and failure reports.

## Safety and pilot limitations

- No authentication or user-scoped authorization is implemented.
- The policy corpus is fictional; replace it only with approved, versioned, access-controlled sources after privacy, security, accessibility, and operational review.
- No ticket, letter, payroll, or other external system is connected.
- No user validation has been completed; proposed KPI targets are not measured results.

See `specs/` for the problem, employee workflow, stories, acceptance criteria, AI charter, risk register, and backlog; `docs/` for test/UAT, KPI, release, model, and behavior cards; and `AI_USAGE_LOG.md` for AI-assisted work and review limits.
