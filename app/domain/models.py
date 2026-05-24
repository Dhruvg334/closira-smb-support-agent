from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


Role = Literal["user", "assistant", "system"]


class Message(BaseModel):
    role: Role
    content: str


class CustomerProfile(BaseModel):
    service_interest: str | None = None
    booking_for: str | None = None
    preferred_booking_channel: str | None = None


class AnswerResult(BaseModel):
    covered_by_sop: bool
    answer: str
    confidence: float
    sop_gap: str | None = None


class EscalationDecision(BaseModel):
    required: bool
    reason: str | None = None


class ConversationSummary(BaseModel):
    customer_intent: str
    key_details_collected: dict[str, Any]
    sop_gaps_identified: list[str]
    escalation_required: bool
    escalation_reason: str | None
    recommended_next_action: str


class ConversationState(BaseModel):
    messages: list[Message] = Field(default_factory=list)
    customer_profile: CustomerProfile = Field(default_factory=CustomerProfile)
    unanswered_count: int = 0
    sop_gaps: list[str] = Field(default_factory=list)
    escalation_required: bool = False
    escalation_reason: str | None = None
    session_complete: bool = False
    last_ai_response: str = ""