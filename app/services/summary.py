from app.domain.models import ConversationState, ConversationSummary


def build_local_summary(state: ConversationState) -> ConversationSummary:
    profile = state.customer_profile.model_dump()

    if profile.get("service_interest"):
        customer_intent = f"Customer is interested in {profile['service_interest']}."
    elif state.sop_gaps:
        customer_intent = "Customer asked questions not covered by the SOP."
    else:
        customer_intent = "Customer made a general enquiry."

    if state.escalation_required:
        next_action = "Human team should review the conversation and respond directly."
    elif profile.get("preferred_booking_channel"):
        next_action = f"Proceed with booking support via {profile['preferred_booking_channel']}."
    elif profile.get("service_interest"):
        next_action = "Ask remaining qualification questions and guide customer to booking."
    else:
        next_action = "Continue qualification and answer SOP-covered questions."

    return ConversationSummary(
        customer_intent=customer_intent,
        key_details_collected={k: v for k, v in profile.items() if v is not None},
        sop_gaps_identified=state.sop_gaps,
        escalation_required=state.escalation_required,
        escalation_reason=state.escalation_reason,
        recommended_next_action=next_action,
    )