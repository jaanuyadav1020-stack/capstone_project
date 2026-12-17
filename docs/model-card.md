# Model/system card — prototype v0.13

- **System:** Employee Self-Service Assistant prototype.
- **Model:** No generative model or embedding service used. Local extractive RAG indexes policy sections and uses BM25, phrase/title boosts, and policy-specific synonym normalization to rank evidence.
- **Intended use:** Test an interactive employee policy assistant that returns section-cited sample text, source-authored plain-language explanations, and grounded follow-ups over 13 fictional Northstar Works Ltd. HR/IT policies.
- **Out of scope:** Actual company policy guidance, employee records, payroll calculations, employment decisions, external actions, and production advice.
- **Inputs/outputs:** Text question and optional previous citation context; structured source text, source-authored explanation, suggested follow-up questions, citations including policy ID, section, owner, applicability, location, employee category, effective date and fictional-sample status, retrieval relevance score, handoff indicator, and request ID.
- **Known limits:** Small fictional corpus effective 1 January 2026; sparse lexical ranking and hand-maintained synonyms are not dense semantic embeddings; explanations are manually authored rather than generated; corpus is not approved company policy; no authentication, external integrations, user study, or calibrated confidence. Ticket and letter action workflows are not implemented.
- **Evaluation:** `eval/cases.json` contains 63 regression cases and `eval/suites.json` selects 14 smoke cases. Python retrieval/unit/API tests, live and offline TypeScript evaluation, red-team injection checks, and Playwright UI tests are also used. The test set is not representative enough for production.
- **Monitoring:** Request ID, route, latency, and handoff logs; no question content is logged. Inference cost is not applicable because no model provider is used. Add privacy-reviewed traces only after review.
