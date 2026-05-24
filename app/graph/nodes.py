from typing import Any

from app.config import ESCALATION_LOG_PATH
from app.domain.models import ConversationState, Message
from app.providers.llm_provider import LLMProvider
from app.services.escalation import detect_escalation
from app.services.event_logger import log_jsonl
from app.services.qualification import update_customer_profile, next_qualification_question
from app.services.sop_answering import answer_from_sop


SUMMARY_COMMANDS = {"summary", "end", "finish", "done", "close session"}


def receive_input_node(state: dict[str, Any]) -> dict[str, Any]:
    user_message = state["current_user_message"].strip()

    conversation_state: ConversationState = state["conversation_state"]
    conversation_state.messages.append(Message(role="user", content=user_message))

    state["conversation_state"] = conversation_state
    state["is_summary_request"] = user_message.lower() in SUMMARY_COMMANDS

    return state


def update_profile_node(state: dict[str, Any]) -> dict[str, Any]:
    conversation_state: ConversationState = state["conversation_state"]
    user_message = state["current_user_message"]

    conversation_state.customer_profile = update_customer_profile(
        profile=conversation_state.customer_profile,
        message=user_message,
    )

    state["conversation_state"] = conversation_state
    return state


def escalation_detection_node(state: dict[str, Any]) -> dict[str, Any]:
    conversation_state: ConversationState = state["conversation_state"]
    user_message = state["current_user_message"]

    escalation = detect_escalation(
        user_message=user_message,
        unanswered_count=conversation_state.unanswered_count,
    )

    state["escalation_required"] = escalation.required
    state["escalation_reason"] = escalation.reason

    return state


def sop_answering_node(state: dict[str, Any]) -> dict[str, Any]:
    conversation_state: ConversationState = state["conversation_state"]
    user_message = state["current_user_message"]
    sop = state["sop"]

    answer_result = answer_from_sop(user_message, sop)

    state["answer_result"] = answer_result

    if not answer_result.covered_by_sop:
        conversation_state.unanswered_count += 1

        if answer_result.sop_gap:
            conversation_state.sop_gaps.append(answer_result.sop_gap)

        state["escalation_required"] = True
        state["escalation_reason"] = "Out-of-scope question not covered by SOP"

    state["conversation_state"] = conversation_state
    return state


def lead_qualification_node(state: dict[str, Any]) -> dict[str, Any]:
    conversation_state: ConversationState = state["conversation_state"]
    sop = state["sop"]
    answer_result = state["answer_result"]

    response = answer_result.answer

    follow_up_question = next_qualification_question(
        profile=conversation_state.customer_profile,
        sop=sop,
    )

    if follow_up_question:
        response = f"{response}\n\n{follow_up_question}"

    conversation_state.last_ai_response = response
    conversation_state.messages.append(Message(role="assistant", content=response))

    state["conversation_state"] = conversation_state
    return state


def human_handoff_node(state: dict[str, Any]) -> dict[str, Any]:
    conversation_state: ConversationState = state["conversation_state"]
    reason = state.get("escalation_reason") or "Escalation required"

    conversation_state.escalation_required = True
    conversation_state.escalation_reason = reason

    response = (
        "I’m going to hand this over to a human team member. "
        f"Reason: {reason}."
    )

    conversation_state.last_ai_response = response
    conversation_state.messages.append(Message(role="assistant", content=response))

    log_jsonl(
        ESCALATION_LOG_PATH,
        {
            "event_type": "escalation",
            "reason": reason,
            "latest_user_message": state["current_user_message"],
            "customer_profile": conversation_state.customer_profile.model_dump(),
            "sop_gaps": conversation_state.sop_gaps,
        },
    )

    state["conversation_state"] = conversation_state
    return state


def summary_node(state: dict[str, Any]) -> dict[str, Any]:
    conversation_state: ConversationState = state["conversation_state"]
    llm_provider: LLMProvider = state["llm_provider"]

    conversation_state.session_complete = True

    summary = llm_provider.generate_summary(conversation_state)
    response = summary.model_dump_json(indent=2)

    conversation_state.last_ai_response = response
    conversation_state.messages.append(Message(role="assistant", content=response))

    state["conversation_state"] = conversation_state
    return state