from abc import ABC, abstractmethod

from app.domain.models import ConversationState, ConversationSummary
from app.services.summary import build_local_summary


class LLMProvider(ABC):
    @abstractmethod
    def generate_summary(self, state: ConversationState) -> ConversationSummary:
        raise NotImplementedError


class LocalFallbackProvider(LLMProvider):
    def generate_summary(self, state: ConversationState) -> ConversationSummary:
        return build_local_summary(state)