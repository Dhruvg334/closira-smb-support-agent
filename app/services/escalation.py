from app.domain.models import EscalationDecision


EXPLICIT_HUMAN_TERMS = [
    "human",
    "agent",
    "manager",
    "representative",
    "speak to someone",
    "talk to someone",
    "call me",
    "escalate",
]

COMPLAINT_TERMS = [
    "complaint",
    "angry",
    "frustrated",
    "unhappy",
    "bad service",
    "terrible",
    "disappointed",
    "not satisfied",
    "refund",
]

MEDICAL_TERMS = [
    "medical",
    "doctor",
    "safe",
    "safety",
    "pregnant",
    "pregnancy",
    "allergy",
    "infection",
    "swelling",
    "pain",
    "side effect",
    "risk",
    "medicine",
    "diagnosis",
]

PRICE_NEGOTIATION_TERMS = [
    "discount",
    "cheaper",
    "negotiate",
    "reduce price",
    "best price",
    "offer",
    "bargain",
]


def _contains_any(text: str, terms: list[str]) -> bool:
    return any(term in text for term in terms)


def detect_escalation(user_message: str, unanswered_count: int) -> EscalationDecision:
    text = user_message.lower().strip()

    if _contains_any(text, EXPLICIT_HUMAN_TERMS):
        return EscalationDecision(
            required=True,
            reason="Explicit request for human handoff",
        )

    if _contains_any(text, COMPLAINT_TERMS):
        return EscalationDecision(
            required=True,
            reason="Complaint or frustrated sentiment detected",
        )

    if _contains_any(text, MEDICAL_TERMS):
        return EscalationDecision(
            required=True,
            reason="Medical question detected",
        )

    if _contains_any(text, PRICE_NEGOTIATION_TERMS):
        return EscalationDecision(
            required=True,
            reason="Pricing negotiation detected",
        )

    if unanswered_count > 2:
        return EscalationDecision(
            required=True,
            reason="More than 2 unanswered SOP questions",
        )

    return EscalationDecision(required=False)