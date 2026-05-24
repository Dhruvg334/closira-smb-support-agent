from typing import Any

from app.domain.models import CustomerProfile


def update_customer_profile(profile: CustomerProfile, message: str) -> CustomerProfile:
    text = message.lower().strip()
    updated = profile.model_copy(deep=True)

    if updated.service_interest is None:
        if "botox" in text:
            updated.service_interest = "Botox"
        elif "filler" in text:
            updated.service_interest = "Fillers"
        elif "consult" in text:
            updated.service_interest = "Consultation"

    if updated.booking_for is None:
        if "myself" in text or "for me" in text or "for myself" in text:
            updated.booking_for = "Self"
        elif (
            "someone else" in text
            or "friend" in text
            or "wife" in text
            or "husband" in text
            or "mother" in text
            or "father" in text
        ):
            updated.booking_for = "Someone else"

    if updated.preferred_booking_channel is None:
        if "whatsapp" in text:
            updated.preferred_booking_channel = "WhatsApp"
        elif "website" in text:
            updated.preferred_booking_channel = "Website"

    return updated


def next_qualification_question(
    profile: CustomerProfile,
    sop: dict[str, Any],
) -> str | None:
    questions = sop.get("qualification_questions", {})

    if profile.service_interest is None:
        return questions.get("service_interest")

    if profile.booking_for is None:
        return questions.get("booking_for")

    if profile.preferred_booking_channel is None:
        return questions.get("preferred_booking_channel")

    return None