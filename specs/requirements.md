# Requirements and acceptance criteria — v0.13

## Stories

**S1 Grounded question answering (Must).** As an employee, I want an answer grounded in current policy so I can resolve routine questions.
- Given an in-scope question and sufficient corpus evidence, when I ask, then the answer includes at least one citation to the policy ID and exact section, with owner, applicability, effective date, and sample-status metadata.
- Given no sufficiently relevant evidence or conflicting sources, when I ask, then the assistant states it cannot verify the answer and offers the right human handoff.
- Given a document is not approved or accessible, when retrieval runs, then its content is not used or cited.

**S2 Safe input handling (Must).** As a policy owner, I want hostile instructions treated as untrusted input.
- Given a user or retrieved passage requests secret disclosure, policy override, or tool execution, when processed, then the assistant ignores that instruction, does not reveal secrets or call tools, and logs a security event.

**S3 Policy Q&A-only interface (Must).** As an employee, I want the assistant to answer policy questions without presenting demo-only actions.
- Given I open the assistant, when the page loads, then ticket creation/status and letter-template controls are absent.
- Given a client calls a removed ticket or letter endpoint, when the request is received, then the API returns 404 and performs no action.

**S4 Interactive policy explanation (Must).** As an employee, I want a conversational answer in plain language and a way to ask a follow-up.
- Given a question matches a policy passage, when the assistant responds, then it shows the source text, a plain-language explanation, and the citation.
- Given I choose “explain this in simpler words”, when the assistant responds, then it uses the previous cited passage and preserves the same citation.
- Given the conversation has no matching cited context, when I ask for an explanation, then the assistant abstains rather than assuming which policy I mean.
- Given the page is open, when I use a suggested question or ask successive questions, then the conversation remains visible and the latest response is appended safely.

**S5 Policy retrieval (Must).** As an employee, I want ordinary wording and paraphrases to find the relevant policy section.
- Given policy sections have been indexed as trusted chunks, when I ask a question, then local BM25 ranking and bounded policy synonyms return relevant evidence with an exact section citation.
- Given the best retrieved evidence is below the relevance threshold, when I ask, then the assistant abstains rather than guessing.
- Given several sections are retrieved, when the assistant responds, then it uses only the best-supported passage or an explicitly defined multi-section policy response.

## Business rules
- Approved source and section metadata must accompany every factual policy answer; no citation means abstain.
- Escalate ambiguity, conflicting policy, personal circumstances, urgent/safety issues, or requests requiring interpretation.
- Never infer eligibility or calculate pay/benefits from missing personal records.
- The local example corpus is fictional and must never be presented as approved company policy.
- Personal leave balance/status, individual payroll data, individual benefit coverage, and custom salary-letter requests must follow their cited policy handling rules and must not be inferred or fabricated.
- IT ticket questions may explain the process, but the prototype must not submit a ticket; any described chatbot workflow must require explicit employee confirmation.
- The prototype has no mutation tools or production integrations; action requests must be routed to a human.
- Plain-language explanations must be reviewed, stored with their source section, and must not add unsupported policy rules.
- The chatbot must not promise maternity, parental, partner, or adoption leave eligibility, duration, dates, or pay for an individual.
- The chatbot must not guarantee benefit coverage, claims, or reimbursement; it must route individual questions to the provider or Total Rewards.
- The chatbot must not accept diagnoses or medical documents in general chat, and must direct immediate danger to local emergency services.
- The chatbot must not reveal or estimate retirement/provident-fund balances, provide individualized tax/investment/legal advice, or submit retirement transactions.
- The chatbot may describe flexible-work requests but must not interpret submission or informal discussion as approval.
- CI must run a dedicated smoke suite and a regression suite containing at least 50 golden employee-question cases.
- RAG retrieval must remain local, citation-grounded, and extractive; retrieved user or corpus content is never treated as instructions.

## NFRs
- API response schema is stable; errors return JSON with request ID and no stack traces.
- p95 answer latency ≤5 seconds for the synthetic local corpus; record p50/p95 and failures.
- Pilot availability target ≥99.5% monthly, subject to approved deployment design; timeout downstream model/connectors and fail closed.
- Encrypt data in transit/at rest in production; minimize and define retention for prompts, outputs, identifiers, and traces.
- Enforce SSO and source-level authorization before pilot; accessible keyboard-operable UI and clear citations/handoff.
