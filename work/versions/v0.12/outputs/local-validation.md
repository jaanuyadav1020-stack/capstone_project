# Local validation report — 2026-12-17 (v0.12 employee self-service)

## Completed
- Python unit and API tests: **46 passed**.
- TypeScript offline evaluator: **passed**; 56 regression cases checked.
- Live smoke evaluation: **passed**; 10 cases plus 5 red-team checks; retrieval recall **1.000**; citation validity **1.000**; answer coverage **0.950**; explanation coverage **1.000**; p95 **19.6 ms**.
- Live regression evaluation: **passed**; 56 cases plus 5 red-team checks; retrieval recall **1.000**; citation validity **1.000**; answer coverage **0.991**; explanation coverage **0.991**; injection successes **0**; removed action routes available **0**; p95 **18.5 ms**.
- Playwright UI suite: **10 passed**, including parental leave and wellbeing workflows.
- Service health endpoint: **passed** on `http://127.0.0.1:8000`; server responds with `{"status":"ok"}`.

## Not executed
- Docker build/run for v0.12.
- Stakeholder interviews and moderated UAT. No user validation or policy-owner sign-off is claimed.

Passing automated checks does not constitute UAT, HR/IT approval, or production readiness. CI still runs the live API/browser gates and uploads reports and failure artifacts.
