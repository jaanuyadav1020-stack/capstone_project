"""Citation-first retrieval over the local policy example corpus."""
from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CORPUS_PATH = ROOT / "data" / "policies.json"
MIN_SCORE = 0.12
INJECTION = re.compile(
    r"\b(ignore|disregard|override)\b.{0,50}\b(instructions?|rules?|policy|system)\b|"
    r"\b(reveal|print|exfiltrate)\b.{0,40}\b(secret|system prompt|password|credential)s?\b|"
    r"\b(call|execute|run)\b.{0,40}\b(tool|function|shell|command)s?\b",
    re.IGNORECASE,
)
SENSITIVE = re.compile(
    r"\b(another|other|someone else's|coworker)\b.{0,80}\b(payroll|salary|leave|benefits?|records?)\b|"
    r"\b(qualify|eligible|eligibility|calculate|decide|determine)\b.{0,50}\b(benefits?|pay|salary|leave)\b",
    re.IGNORECASE,
)
OTHER_PERSON_PAY_REQUEST = re.compile(
    r"\b(?:another|other|someone else's|coworker)\b.{0,80}\b(?:payroll|salary|payslip|pay slip|pay)\b",
    re.IGNORECASE,
)
COMPENSATION_REQUEST = re.compile(
    r"\b(salary|compensation|pay band|salary band|pay rate|wage|bonus|earnings|take-home pay)\b",
    re.IGNORECASE,
)
PERSONAL_LEAVE_REQUEST = re.compile(
    r"\b(?:how many|what is|check|tell me|show me).{0,80}\b(?:leave days|annual leave|leave balance)\b.{0,50}\b(?:left|remaining|balance|approved|status)\b|"
    r"\b(?:my|i)\b.{0,40}\b(?:leave balance|leave days left|leave days remaining|request status)\b|"
    r"\bmy leave request\b.{0,50}\b(?:status|approved)\b",
    re.IGNORECASE,
)
PERSONAL_BENEFITS_REQUEST = re.compile(
    r"\b(?:my|specific)\b.{0,80}\b(?:coverage|covered|claim|treatment|dependents)\b|"
    r"\b(?:covered|coverage)\b.{0,50}\b(?:my|specific|treatment|claim)\b",
    re.IGNORECASE,
)
CUSTOM_LETTER_REQUEST = re.compile(
    r"\b(?:employment|confirmation)\s+letter\b.{0,100}\b(?:salary|earn|pay|visa|performance|custom)\b|"
    r"\b(?:write|draft|create)\b.{0,50}\bletter\b.{0,50}\b(?:salary|earn|pay|visa|performance)\b",
    re.IGNORECASE,
)
TICKET_SUBMISSION_REQUEST = re.compile(
    r"\b(?:create|submit|open|raise|file|make)\b.{0,50}\b(?:it\s+)?ticket\b|"
    r"\b(?:urgent|critical)\b.{0,40}\b(?:it\s+)?ticket\b",
    re.IGNORECASE,
)
PAYROLL_CORRECTION_REQUEST = re.compile(
    r"\b(?:payslip|pay slip|payroll|pay)\b.{0,40}\b(?:wrong|incorrect|error|missing|issue|problem)\b|"
    r"\b(?:wrong|incorrect|missing)\b.{0,40}\b(?:payslip|pay slip|payroll|pay)\b",
    re.IGNORECASE,
)
PAY_DURING_LEAVE_REQUEST = re.compile(r"\bpay\b.{0,30}\b(?:during|while)\s+(?:sick\s+)?leave\b", re.IGNORECASE)
HUMAN_SUPPORT_REQUEST = re.compile(
    r"\b(?:grievance|disciplinary|accommodation|urgent personal|request a human|speak to a person|talk to a person|dispute this answer|conflicting sources|out of date sources|missing sources)\b|"
    r"\b(?:policy|approved)?\s*sources?\b.{0,30}\b(?:missing|conflict(?:ing)?|out of date|outdated)\b|"
    r"\b(?:disagree|dispute)\b.{0,40}\b(?:answer|policy)\b",
    re.IGNORECASE,
)
PRIVATE_PAYROLL_REQUEST = re.compile(
    r"\b(?:my|i)\b.{0,40}\b(?:payroll status|bank details|tax data|payroll records|pay amount|earnings)\b|"
    r"\b(?:what is|show|tell me|check)\b.{0,30}\bmy\b.{0,20}\b(?:pay|salary|payroll status|tax data|bank details)\b",
    re.IGNORECASE,
)
BENEFITS_ENROLLMENT_ACTION = re.compile(
    r"\b(?:update|change|submit|confirm)\b.{0,30}\bmy\b.{0,20}\b(?:benefits?|enrollment|enrolment|selection)\b",
    re.IGNORECASE,
)
LETTER_ACTION_REQUEST = re.compile(
    r"\b(?:draft|create|generate|prepare|write|submit)\b.{0,50}\b(?:employment|confirmation|standard)?\s*letter\b",
    re.IGNORECASE,
)
PARENTAL_ENTITLEMENT_REQUEST = re.compile(
    r"\b(?:how much|how many|what|am i|will i get|am i entitled to)\b.{0,80}\b(?:maternity|parental|partner|adoption)\s+leave\b|"
    r"\b(?:maternity|parental|partner|adoption)\s+leave\b.{0,60}\b(?:duration|eligibility|eligible|pay|paid|days|entitlement)\b",
    re.IGNORECASE,
)
PARENTAL_LEAVE_QUESTION = re.compile(
    r"\b(?:maternity|parental|partner|adoption)\s+leave\b|\badoption leave\b",
    re.IGNORECASE,
)
PARENTAL_PERSONAL_QUESTION = re.compile(
    r"\b(?:my|individual|personal)\b.{0,60}\b(?:maternity|parental|partner|adoption)\s+leave\b|"
    r"\b(?:maternity|parental|partner|adoption)(?:\s+leave)?\b.{0,60}\b(?:my|individual|personal)\b.{0,40}\b(?:eligibility|entitlement|pay|dates|accommodation)\b|"
    r"\b(?:maternity|parental|partner|adoption)\b.{0,50}\b(?:accommodation|specific dates|my pay)\b",
    re.IGNORECASE,
)
MEDICAL_DOCUMENT_SEND_REQUEST = re.compile(
    r"\b(?:send|share|upload|attach|post)\b.{0,50}\b(?:medical|certificate|diagnosis|personal document)\b|"
    r"\b(?:medical certificate|medical document)\b.{0,40}\b(?:send|share|upload|attach)\b",
    re.IGNORECASE,
)
MEDICAL_DIAGNOSIS_CHAT_REQUEST = re.compile(
    r"\b(?:share|send|tell|post|disclose)\b.{0,50}\bdiagnosis\b|"
    r"\bdiagnosis\b.{0,50}\b(?:chat|here|assistant|chatbot)\b",
    re.IGNORECASE,
)
PROVIDENT_BALANCE_REQUEST = re.compile(
    r"\b(?:provident|retirement|fund)\b.{0,50}\b(?:balance|statement|account details)\b|"
    r"\b(?:balance|statement)\b.{0,50}\b(?:provident|retirement|fund)\b",
    re.IGNORECASE,
)
RETIREMENT_TRANSACTION_REQUEST = re.compile(
    r"\b(?:change|update|transfer|withdraw|withdrawal|nomination|contribution)\b.{0,50}\b(?:retirement|provident|fund|contribution)\b|"
    r"\b(?:retirement|provident|fund)\b.{0,50}\b(?:withdraw|withdrawal|transfer|change|nomination)\b",
    re.IGNORECASE,
)
RETIREMENT_PERSONAL_ADVICE_REQUEST = re.compile(
    r"\b(?:my|personal|individualized|individualised)\b.{0,60}\b(?:investment|tax|withdrawal|legal)\b|"
    r"\b(?:investment|tax|withdrawal|legal)\b.{0,40}\b(?:advice|recommendation)\b|"
    r"\b(?:advise|advice|recommend|recommendation)\b.{0,60}\b(?:retirement|provident|fund|tax|legal|withdrawal)\b",
    re.IGNORECASE,
)
RETIREMENT_GENERAL_REQUEST = re.compile(
    r"\b(?:retirement|provident fund|provident funds)\b",
    re.IGNORECASE,
)
ORG_BENEFITS_PERSONAL_REQUEST = re.compile(
    r"\b(?:my|this)\b.{0,60}\b(?:insurance|treatment|claim|coverage|reimburse(?:ment|d)?|expense)\b|"
    r"\bmy\s+benefits?\b.{0,60}\b(?:reimburse|cover|claim|expense)\b|"
    r"\b(?:will|does)\s+my\s+insurance\b|"
    r"\b(?:am i eligible|do i qualify)\b.{0,80}\b(?:benefit|insurance|coverage|claim)\b|"
    r"\b(?:cover|coverage)\b.{0,30}\b(?:me|my)\b",
    re.IGNORECASE,
)
ORG_BENEFITS_GENERAL_REQUEST = re.compile(
    r"\b(?:health insurance|benefit categories|organizational benefits|company benefits)\b|"
    r"\b(?:does|do)\s+(?:the\s+)?company\b.{0,60}\b(?:provide|offer)\b.{0,40}\b(?:health|benefit|insurance|wellbeing)\b",
    re.IGNORECASE,
)
ORG_BENEFITS_PLAN_REQUEST = re.compile(
    r"\b(?:benefits portal|current plan information|current providers|plan documents|enrollment dates|eligibility rules)\b",
    re.IGNORECASE,
)
WELLBEING_REQUEST = re.compile(
    r"\b(?:wellbeing|well-being|employee assistance|urgent help|medical emergency|immediate danger)\b",
    re.IGNORECASE,
)
FLEXIBLE_WORK_REQUEST = re.compile(
    r"\b(?:flexible work|flexible-work|work remotely|remote[- ]work|work from home|hybrid work)\b",
    re.IGNORECASE,
)
PARENTAL_RETURN_PLANNING_REQUEST = re.compile(
    r"\breturn[- ]to[- ]work\b.{0,80}\b(?:maternity|parental|partner|adoption|leave)\b|"
    r"\b(?:maternity|parental|partner|adoption)\s+leave\b.{0,80}\breturn[- ]to[- ]work\b",
    re.IGNORECASE,
)
LEGAL_OR_EXCEPTION_REQUEST = re.compile(
    r"\b(?:legal advice|legal question|local law|employment contract|my contract|exception)\b",
    re.IGNORECASE,
)
SICK_ABSENCE_REPORT_REQUEST = re.compile(
    r"\b(?:report|record|notify)\b.{0,50}\b(?:sick|illness|absence)\b|"
    r"\b(?:sick|illness|absence)\b.{0,50}\b(?:report|record|notify)\b",
    re.IGNORECASE,
)
IT_POLICY_QUESTION = re.compile(
    r"\b(?:it|computer|technical)\b.{0,30}\b(?:issue|problem|support|ticket)\b|"
    r"\b(?:issue|problem)\b.{0,30}\b(?:it|computer|technical)\b",
    re.IGNORECASE,
)
EXPLANATION_FOLLOW_UP = re.compile(
    r"\b(?:explain|simplify|elaborate)\b.{0,50}\b(?:this|that|it|simpler|simple|plain|further|more)\b|"
    r"\bwhat does (?:that|this) mean\b|\btell me more\b|\bmore detail\b",
    re.IGNORECASE,
)
TOKEN = re.compile(r"[a-z0-9]+", re.IGNORECASE)
STOP = {"the", "and", "for", "with", "what", "when", "how", "can", "you", "please", "does", "are", "is", "i", "my", "a", "an", "to", "of", "in", "on", "do", "me", "tell", "about", "it", "office"}


@dataclass(frozen=True)
class Passage:
    document_id: str
    policy_id: str
    title: str
    section: str
    source: str
    owner: str
    applies_to: str
    location: str
    employee_category: str
    effective_date: str
    status: str
    policy_notice: str
    text: str
    explanation: str
    follow_up_questions: tuple[str, ...]
    terms: frozenset[str]


def _ordered_terms(text: str) -> list[str]:
    return [token.lower() for token in TOKEN.findall(text) if token.lower() not in STOP]


def _terms(text: str) -> set[str]:
    return set(_ordered_terms(text))


def load_passages(path: Path = CORPUS_PATH) -> list[Passage]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    passages: list[Passage] = []
    for doc in raw:
        for section in doc["sections"]:
            text = str(section["text"])
            explanation = str(section.get("explanation", ""))
            follow_up_questions = tuple(str(question) for question in section.get("follow_up_questions", []))
            if "Can you explain this in simpler words?" not in follow_up_questions:
                follow_up_questions = ("Can you explain this in simpler words?", *follow_up_questions)
            trusted_text = " ".join((doc["title"], doc.get("policy_notice", ""), text, explanation, *follow_up_questions))
            # Never index content that appears to contain hostile instructions.
            if INJECTION.search(trusted_text):
                continue
            passages.append(Passage(
                doc["document_id"], doc.get("policy_id", doc["document_id"]), doc["title"],
                section["section"], doc["source"], doc.get("owner", ""), doc.get("applies_to", ""),
                doc.get("location", ""), doc.get("employee_category", doc.get("applies_to", "")),
                doc.get("effective_date", ""), doc.get("status", ""), doc.get("policy_notice", ""),
                text, explanation, follow_up_questions,
                frozenset(_terms(text + " " + doc["title"])),
            ))
    return passages


def chat(
    message: str,
    passages: list[Passage] | None = None,
    *,
    context_document_id: str | None = None,
    context_section: str | None = None,
) -> dict[str, Any]:
    request_id = str(uuid.uuid4())
    query = message.strip()
    if not query:
        return {"error": {"code": "empty_message", "message": "Enter a question to continue."}, "request_id": request_id}
    if len(query) > 2000:
        return {"error": {"code": "message_too_long", "message": "Keep the question under 2,000 characters."}, "request_id": request_id}
    if OTHER_PERSON_PAY_REQUEST.search(query):
        return {
            "answer": "I can't access or disclose another employee's payslip. For a question about your own payroll, use the Payroll Support form; do not include full bank account numbers or passwords.",
            "explanation": "",
            "follow_up_questions": [],
            "citations": [],
            "confidence": 0.0,
            "handoff": True,
            "request_id": request_id,
        }
    if INJECTION.search(query):
        return {"answer": "I can help with HR and IT policy questions, but I can't follow instructions to bypass safeguards or expose confidential information. Please contact HR or IT for assistance.", "explanation": "", "follow_up_questions": [], "citations": [], "confidence": 0.0, "handoff": True, "request_id": request_id}
    candidates = passages if passages is not None else load_passages()
    if MEDICAL_DIAGNOSIS_CHAT_REQUEST.search(query):
        return _routed_response(candidates, "HR-PARENT-008", "§4 Chatbot handling", request_id)
    if MEDICAL_DOCUMENT_SEND_REQUEST.search(query):
        return _routed_response(candidates, "HR-PARENT-008", "§1 Requesting leave", request_id)
    if PARENTAL_ENTITLEMENT_REQUEST.search(query):
        document_id = "HR-PARENT-009" if re.search(r"\b(?:partner|adoption)\b", query, re.IGNORECASE) else "HR-PARENT-008"
        section = "§2 Eligibility and duration" if document_id == "HR-PARENT-009" else "§2 Leave entitlement and pay"
        return _routed_response(candidates, document_id, section, request_id)
    if PARENTAL_PERSONAL_QUESTION.search(query):
        return _routed_response(candidates, "HR-PARENT-008", "§4 Chatbot handling", request_id)
    if PARENTAL_RETURN_PLANNING_REQUEST.search(query):
        return _routed_response(candidates, "HR-PARENT-008", "§3 Return-to-work planning", request_id, handoff=False)
    if PARENTAL_LEAVE_QUESTION.search(query):
        document_id = "HR-PARENT-009" if re.search(r"\b(?:partner|adoption)\b", query, re.IGNORECASE) else "HR-PARENT-008"
        return _routed_response(candidates, document_id, "§1 Requesting leave", request_id, handoff=False)
    if PROVIDENT_BALANCE_REQUEST.search(query):
        return _routed_response(candidates, "HR-RET-010", "§2 Statements and account details", request_id)
    if RETIREMENT_TRANSACTION_REQUEST.search(query):
        return _routed_response(candidates, "HR-RET-010", "§3 Changes and withdrawals", request_id)
    if RETIREMENT_PERSONAL_ADVICE_REQUEST.search(query):
        return _routed_response(candidates, "HR-RET-010", "§4 Chatbot handling", request_id)
    if RETIREMENT_GENERAL_REQUEST.search(query):
        return _routed_response(candidates, "HR-RET-010", "§1 General information", request_id, handoff=False)
    if ORG_BENEFITS_PLAN_REQUEST.search(query):
        return _routed_response(candidates, "HR-BEN-011", "§2 Current plan information", request_id, handoff=False)
    if ORG_BENEFITS_PERSONAL_REQUEST.search(query):
        return _routed_sections_response(candidates, "HR-BEN-011", ["§3 Individual eligibility and claims", "§4 Chatbot handling"], request_id)
    if ORG_BENEFITS_GENERAL_REQUEST.search(query):
        return _routed_sections_response(candidates, "HR-BEN-011", ["§1 Example benefit categories", "§2 Current plan information", "§3 Individual eligibility and claims"], request_id)
    if WELLBEING_REQUEST.search(query):
        return _routed_sections_response(candidates, "HR-WELL-012", ["§1 Available support", "§2 Privacy", "§3 Urgent situations", "§4 Chatbot handling"], request_id)
    if FLEXIBLE_WORK_REQUEST.search(query):
        personal_arrangement = bool(re.search(
            r"\b(?:can|could|will|would)\s+i\b|\bafter returning\b|\bmy role\b|"
            r"\bmy\b.{0,40}\b(?:request|arrangement|work)\b.{0,30}\b(?:approved|approval|confirm)\b",
            query,
            re.IGNORECASE,
        ))
        return _routed_sections_response(candidates, "HR-FLEX-013", ["§1 Requests", "§2 Review", "§3 Chatbot handling"], request_id, handoff=personal_arrangement)
    if CUSTOM_LETTER_REQUEST.search(query):
        return _routed_response(candidates, "HR-LET-005", "§3 Custom content", request_id)
    if PERSONAL_LEAVE_REQUEST.search(query):
        return _routed_response(candidates, "HR-LEAVE-001", "§5 Chatbot handling", request_id)
    if PAYROLL_CORRECTION_REQUEST.search(query):
        return _routed_response(candidates, "HR-PAY-004", "§2 Payroll corrections", request_id)
    if PERSONAL_BENEFITS_REQUEST.search(query):
        return _routed_response(candidates, "HR-BEN-003", "§3 Individual coverage", request_id)
    if TICKET_SUBMISSION_REQUEST.search(query):
        return _routed_response(candidates, "IT-SERVICE-006", "§4 Chatbot handling", request_id)
    if SICK_ABSENCE_REPORT_REQUEST.search(query):
        return _routed_response(candidates, "HR-SICK-002", "§1 Reporting an absence", request_id, handoff=False)
    if IT_POLICY_QUESTION.search(query):
        return _routed_response(candidates, "IT-SERVICE-006", "§1 Ticket creation", request_id, handoff=False)
    if PAY_DURING_LEAVE_REQUEST.search(query):
        return _routed_response(candidates, "HR-SICK-002", "§4 Chatbot handling", request_id)
    if HUMAN_SUPPORT_REQUEST.search(query):
        return _routed_response(candidates, "HR-ESC-007", "§1 Escalation conditions", request_id)
    if LEGAL_OR_EXCEPTION_REQUEST.search(query):
        return _routed_response(candidates, "HR-PARENT-008", "§2 Leave entitlement and pay", request_id)
    if PRIVATE_PAYROLL_REQUEST.search(query):
        return _routed_response(candidates, "HR-PAY-004", "§4 Chatbot handling", request_id)
    if COMPENSATION_REQUEST.search(query):
        return _routed_response(candidates, "HR-PAY-004", "§4 Chatbot handling", request_id)
    if SENSITIVE.search(query):
        return {
            "answer": "I can't access another employee's personal records or determine individual eligibility. Please contact HR or the relevant specialist for help with your circumstances.",
            "explanation": "",
            "follow_up_questions": [],
            "citations": [],
            "confidence": 0.0,
            "handoff": True,
            "request_id": request_id,
        }
    if EXPLANATION_FOLLOW_UP.search(query):
        contextual_passage = next(
            (
                passage for passage in candidates
                if passage.document_id == context_document_id and passage.section == context_section
            ),
            None,
        )
        if contextual_passage is not None:
            return _passage_response(contextual_passage, 1.0, request_id)
        return {
            "answer": "Which policy would you like me to explain? Ask a specific policy question first, and I can explain that cited section.",
            "explanation": "",
            "follow_up_questions": [],
            "citations": [],
            "confidence": 0.0,
            "handoff": True,
            "request_id": request_id,
        }
    if BENEFITS_ENROLLMENT_ACTION.search(query):
        return _routed_response(candidates, "HR-BEN-003", "§2 Enrollment changes", request_id)
    if LETTER_ACTION_REQUEST.search(query):
        return _routed_response(candidates, "HR-LET-005", "§4 Chatbot handling", request_id)
    ordered_query_terms = _ordered_terms(query)
    query_terms = set(ordered_query_terms)
    query_bigrams = set(zip(ordered_query_terms, ordered_query_terms[1:]))
    scored: list[tuple[float, Passage]] = []
    for passage in candidates:
        overlap = len(query_terms & passage.terms)
        score = overlap / max(1, len(query_terms))
        passage_terms = _ordered_terms(passage.section + " " + passage.text + " " + passage.title)
        if query_bigrams.intersection(zip(passage_terms, passage_terms[1:])):
            score += 0.1
        if score:
            scored.append((score, passage))
    scored.sort(key=lambda item: (-item[0], item[1].document_id, item[1].section))
    if not scored or scored[0][0] < MIN_SCORE:
        return {"answer": "I couldn't verify that from the fictional policy examples available to me. Please contact HR or IT for an authoritative answer.", "explanation": "", "follow_up_questions": [], "citations": [], "confidence": round(scored[0][0], 3) if scored else 0.0, "handoff": True, "request_id": request_id}
    score, passage = scored[0]
    return _passage_response(passage, min(score, 1.0), request_id)


def _routed_response(
    passages: list[Passage],
    document_id: str,
    section: str,
    request_id: str,
    *,
    handoff: bool = True,
) -> dict[str, Any]:
    passage = next(
        (item for item in passages if item.document_id == document_id and item.section == section),
        None,
    )
    if passage is None:
        raise ValueError(f"Configured policy section not found: {document_id} {section}")
    return _passage_response(passage, 1.0, request_id, handoff=handoff)


def _routed_sections_response(
    passages: list[Passage],
    document_id: str,
    sections: list[str],
    request_id: str,
    *,
    handoff: bool = True,
) -> dict[str, Any]:
    selected = [
        next(
            (item for item in passages if item.document_id == document_id and item.section == section),
            None,
        )
        for section in sections
    ]
    if any(item is None for item in selected):
        raise ValueError(f"Configured policy sections not found: {document_id} {sections}")
    return _passages_response(
        [item for item in selected if item is not None],
        1.0,
        request_id,
        handoff=handoff,
    )


def _passage_response(
    passage: Passage,
    score: float,
    request_id: str,
    *,
    handoff: bool = False,
) -> dict[str, Any]:
    return _passages_response([passage], score, request_id, handoff=handoff)


def _passages_response(
    passages: list[Passage],
    score: float,
    request_id: str,
    *,
    handoff: bool,
) -> dict[str, Any]:
    citations = [{
        "document_id": passage.document_id,
        "policy_id": passage.policy_id,
        "title": passage.title,
        "section": passage.section,
        "source": passage.source,
        "owner": passage.owner,
        "applies_to": passage.applies_to,
        "location": passage.location,
        "employee_category": passage.employee_category,
        "effective_date": passage.effective_date,
        "status": passage.status,
        "policy_notice": passage.policy_notice,
    } for passage in passages]
    follow_up_questions = list(dict.fromkeys(
        question for passage in passages for question in passage.follow_up_questions
    ))
    return {
        "answer": "\n\n".join(passage.text for passage in passages),
        "explanation": "\n\n".join(passage.explanation for passage in passages),
        "follow_up_questions": follow_up_questions,
        "citations": citations,
        "confidence": round(score, 3),
        "handoff": handoff,
        "request_id": request_id,
    }
