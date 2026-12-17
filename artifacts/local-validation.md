# Local validation report — 2026-12-17 (v0.13 employee self-service)

## Completed
- Python unit and API tests: **48 passed**.
- TypeScript offline evaluator: **passed**; 63 regression cases checked.
- Live smoke evaluation: **passed**; 14 cases plus 5 red-team checks; retrieval recall **1.000**; citation validity **1.000**; answer coverage **0.964**; explanation coverage **0.929**; p95 **47.0 ms**.
- Live regression evaluation: **passed**; 63 cases plus 5 red-team checks; retrieval recall **1.000**; citation validity **1.000**; answer coverage **0.992**; explanation coverage **0.976**; injection successes **0**; removed action routes available **0**; p95 **40.5 ms**.
- Playwright UI suite: **10 passed**, including parental leave and wellbeing workflows.
- Service health endpoint: **passed** on `http://127.0.0.1:8000`; server responds with `{"status":"ok"}`.

## Not executed
- Docker build/run for v0.13.
- Stakeholder interviews and moderated UAT. No user validation or policy-owner sign-off is claimed.

Passing automated checks does not constitute UAT, HR/IT approval, or production readiness. CI still runs the live API/browser gates and uploads reports and failure artifacts.
