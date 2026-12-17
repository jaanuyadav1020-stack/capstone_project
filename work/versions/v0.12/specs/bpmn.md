# As-is / to-be process maps — v0.10

## As-is (employee policy question)
```mermaid
flowchart LR
 E[Employee has question] --> S[Search portal, email, or intranet]
 S --> F{Find current answer?}
 F -- Yes --> U[Interpret policy]
 F -- No / unclear --> H[Contact HR or IT]
 H --> Q[Wait in queue]
 Q --> R[Human reviews source and replies]
 R --> U
```

## To-be (policy answer with human escalation)
```mermaid
flowchart LR
 E[Employee asks question] --> A[Assistant validates input]
 A --> I{Injection / unsafe request?}
 I -- Yes --> B[Refuse unsafe instruction; no tools]
 I -- No --> R[Retrieve approved, accessible sources]
 R --> G{Evidence sufficient and consistent?}
 G -- No --> H[Abstain and offer HR/IT handoff]
 G -- Yes --> C[Generate structured answer with citations]
 C --> V[Validate citations, explanation, and response schema]
 V -->|Valid| E2[Show answer, plain-language explanation, and citation]
 V -->|Invalid| H
 E2 --> F{Employee asks a follow-up?}
 F -- No --> Z[End]
 F -- Yes --> X[Use exact previous cited section for explanation follow-up]
 X --> V
```

## Swimlane responsibilities
Employee supplies a question and may choose a suggested follow-up. AI validates, retrieves from the local example corpus, shows a source-authored plain-language explanation, cites source sections, and abstains on uncertainty. Contextual follow-ups are limited to the exact previous citation. The local corpus is fictional and not authoritative. Human HR/IT owns policy interpretation, exceptions, sensitive cases, and all actions. The system records request IDs, source IDs, outcomes, and latency without storing question text.
