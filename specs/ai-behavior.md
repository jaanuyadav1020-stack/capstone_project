# AI behavior and agent charter — v0.13

## Current prototype behavior
The prototype uses local extractive RAG over section-level chunks from the Markdown files in `knowledge_base/`; it does not call a hosted LLM or embedding service. BM25 ranking is combined with phrase/title boosts and bounded domain synonym normalization. Up to three candidates are retrieved; responses quote the best-supported section (or explicitly selected sections for defined intents) and use only source-authored explanations. It supports employee policy Q&A across 13 fictional Northstar Works Ltd. HR/IT policies, marked `fictional_sample`, effective 1 January 2026, and not authoritative company policy. Personal-record questions are routed to their designated portals or human support; unsupported requests abstain. Parental entitlements, personal coverage/reimbursement, retirement balances/advice, wellbeing emergencies, and flexible-work approvals receive policy-specific handling. A supported “explain this” follow-up may refer only to the exact passage cited in the previous turn. Injection-like text is never executed and contaminated documents are excluded from evidence. The assistant does not submit tickets or generate letters.

## Response contract
Question-answer contract: `{ answer: string, explanation: string, follow_up_questions: string[], citations: [{document_id, policy_id, title, section, source, owner, applies_to, location, employee_category, effective_date, status, policy_notice}], confidence: number, handoff: boolean, request_id: string }`. The optional request context contains only the previous citation's document and section and is accepted only when that exact source exists. Confidence is retrieval relevance, not probability of truth. Errors use `{error:{code,message},request_id}`.

## Agent charter
- Purpose: help employees find policy guidance from the local example corpus.
- Allowed: retrieve passages from the local corpus; return source-authored explanations, suggested questions, and citations; explain a follow-up using the exact previously cited passage.
- Disallowed: arbitrary network/file access, access to personal records, external messaging, policy modification, payroll/benefit eligibility decisions, external actions, or unapproved tool calls.
- Human approval: all consequential or unsupported questions are handed off; no actions are performed by the prototype.
- Failure: deny by default, return actionable handoff, preserve request ID.

## Production model/prompt controls
If an LLM is added, pin model and prompt versions, require JSON schema validation, source-grounded citation verification, bounded context, tool allowlists, injection isolation, output filtering, timeout/retry budget, and regression evaluation before release. Never treat retrieved/user content as system instructions.
