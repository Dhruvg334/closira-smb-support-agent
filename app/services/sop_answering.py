from typing import Any

from app.domain.models import AnswerResult


PRICE_TERMS = ["price", "cost", "charge", "charges", "how much", "rate", "rates"]
HOUR_TERMS = ["hour", "hours", "open", "opening", "timing", "time"]
BOOKING_TERMS = ["book", "booking", "appointment", "schedule"]
CANCELLATION_TERMS = ["cancel", "cancellation", "reschedule"]


def _contains_any(text: str, terms: list[str]) -> bool:
    return any(term in text for term in terms)


def _is_profile_only_response(text: str) -> bool:
    profile_terms = [
        "botox",
        "fillers",
        "filler",
        "consultation",
        "consultations",
        "myself",
        "for myself",
        "for me",
        "someone else",
        "whatsapp",
        "website",
    ]

    return any(term in text for term in profile_terms)


def answer_from_sop(user_message: str, sop: dict[str, Any]) -> AnswerResult:
    text = user_message.lower().strip()

    services: dict[str, Any] = sop.get("services", {})

    if "botox" in text and _contains_any(text, PRICE_TERMS):
        return AnswerResult(
            covered_by_sop=True,
            answer=services["botox"]["answer"],
            confidence=0.95,
        )

    if ("filler" in text or "fillers" in text) and _contains_any(text, PRICE_TERMS):
        return AnswerResult(
            covered_by_sop=True,
            answer=services["fillers"]["answer"],
            confidence=0.95,
        )

    if ("consultation" in text or "consult" in text) and _contains_any(text, PRICE_TERMS + ["free"]):
        return AnswerResult(
            covered_by_sop=True,
            answer=services["consultations"]["answer"],
            confidence=0.95,
        )

    if _contains_any(text, HOUR_TERMS):
        return AnswerResult(
            covered_by_sop=True,
            answer=f"{sop['business_name']} is open {sop['hours']}.",
            confidence=0.95,
        )

    if _contains_any(text, BOOKING_TERMS):
        return AnswerResult(
            covered_by_sop=True,
            answer=sop["booking"]["answer"],
            confidence=0.95,
        )

    if _contains_any(text, CANCELLATION_TERMS):
        return AnswerResult(
            covered_by_sop=True,
            answer=sop["cancellation"]["answer"],
            confidence=0.95,
        )

    if _is_profile_only_response(text):
        return AnswerResult(
            covered_by_sop=True,
            answer="Noted.",
            confidence=0.80,
        )

    return AnswerResult(
        covered_by_sop=False,
        answer=(
            "I do not have that information in the clinic SOP. "
            "I should hand this over to a human team member instead of guessing."
        ),
        confidence=0.20,
        sop_gap=user_message,
    )