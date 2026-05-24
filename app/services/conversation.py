from typing import Any

from app.config import ESCALATION_LOG_PATH
from app.domain.models import ConversationState, Message
from app.providers.llm_provider import LLMProvider
from app.services.escalation import detect_escalation
from app.services.event_logger import log_jsonl
from app.services.qualification import update_customer_profile, next_qualification_question
from app.services.sop_answering import answer_from_sop


SUMMARY_COMMANDS = {"summary", "end", "finish", "done", "close session"}


class ConversationService:
    def __init__(self, sop: dict[str, Any], llm_provider: LLMProvider):
        self.sop = sop
        self.llm_provider = llm_provider

    def process_user_message(
        self,
        state: ConversationState,
        user_message: str,
    ) -> ConversationState:
        clean_message = user_message.strip()

        state.messages.append(Message(role="user", content=clean_message))

        if clean_message.lower() in SUMMARY_COMMANDS:
            return self._complete_session(state)

        state.customer_profile = update_customer_profile(
            profile=state.customer_profile,
            message=clean_message,
        )

        escalation = detect_escalation(
            user_message=clean_message,
            unanswered_count=state.unanswered_count,
        )

        if escalation.required:
            return self._handoff_to_human(state, escalation.reason)

        answer_result = answer_from_sop(clean_message, self.sop)

        if not answer_result.covered_by_sop:
            state.unanswered_count += 1

            if answer_result.sop_gap:
                state.sop_gaps.append(answer_result.sop_gap)

            return self._handoff_to_human(
                state,
                "Out-of-scope question not covered by SOP",
            )

        response = answer_result.answer

        follow_up_question = next_qualification_question(
            profile=state.customer_profile,
            sop=self.sop,
        )

        if follow_up_question:
            response = f"{response}\n\n{follow_up_question}"

        state.last_ai_response = response
        state.messages.append(Message(role="assistant", content=response))

        return state

    def _handoff_to_human(
        self,
        state: ConversationState,
        reason: str | None,
    ) -> ConversationState:
        state.escalation_required = True
        state.escalation_reason = reason or "Escalation required"

        response = (
            "I’m going to hand this over to a human team member. "
            f"Reason: {state.escalation_reason}."
        )

        state.last_ai_response = response
        state.messages.append(Message(role="assistant", content=response))

        log_jsonl(
            ESCALATION_LOG_PATH,
            {
                "event_type": "escalation",
                "reason": state.escalation_reason,
                "latest_user_message": state.messages[-2].content if len(state.messages) >= 2 else "",
                "customer_profile": state.customer_profile.model_dump(),
                "sop_gaps": state.sop_gaps,
            },
        )

        return state

    def _complete_session(self, state: ConversationState) -> ConversationState:
        state.session_complete = True

        summary = self.llm_provider.generate_summary(state)
        response = summary.model_dump_json(indent=2)

        state.last_ai_response = response
        state.messages.append(Message(role="assistant", content=response))

        return state