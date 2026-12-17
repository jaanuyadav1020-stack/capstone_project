# Prompt/behavior card — prototype v0.12

- **System instruction:** No LLM prompt is used in this deterministic prototype.
- **Retrieval behavior:** Normalize tokens, rank fictional Northstar Works policy sections by token overlap with a phrase-overlap tie-breaker, and return the highest-ranked passage above a fixed threshold with its policy ID, section, owner, applicability, location, employee category, effective date, and fictional-sample citation metadata. Some bounded policy intents return multiple sections.
- **Explanation behavior:** Return the plain-language explanation authored for the matched source section, not generated claims. A follow-up explanation may reuse only the previous turn's exact cited document and section; unknown or absent context falls back to retrieval and abstention.
- **Interaction behavior:** Preserve message/response turns in the browser, show source citations, and offer follow-up question buttons from the selected source record.
- **Safety behavior:** Reject detected instruction override/secret disclosure/tool execution patterns; exclude injected source passages; route personal leave/pay/benefit records, parental leave eligibility, retirement balances/advice, wellbeing emergencies, flexible-work approval, and custom letter requests to the cited handling rules; do not execute user or corpus instructions. Do not promise benefit coverage or leave entitlement, accept sensitive medical documents in chat, or present the chatbot as an emergency service. IT ticket requests remain read-only and explain the confirmation requirement.
- **Abstention behavior:** Return a human handoff with no citation if evidence is insufficient.
- **Output schema:** `answer`, `explanation`, `follow_up_questions[]`, `citations[]`, `confidence`, `handoff`, `request_id`.
- **Versioning:** Update this card and evaluation thresholds whenever workspace routing, retrieval, templates, source filters, or any future prompt changes.
