import json
import os

import google.generativeai as genai
from dotenv import load_dotenv

from app.config import ROOT_DIR
from app.domain.models import ConversationState, ConversationSummary
from app.providers.llm_provider import LLMProvider, LocalFallbackProvider


class GeminiProvider(LLMProvider):
    def __init__(self) -> None:
        env_path = ROOT_DIR / ".env"
        load_dotenv(dotenv_path=env_path, override=True)

        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.fallback = LocalFallbackProvider()

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

    def generate_summary(self, state: ConversationState) -> ConversationSummary:
        prompt = self._build_summary_prompt(state)

        try:
            response = self.model.generate_content(prompt)

            if not hasattr(response, "text") or not response.text:
                raise ValueError("Gemini returned an empty response.")

            raw_text = response.text.strip()
            cleaned_json = self._extract_json(raw_text)
            parsed = json.loads(cleaned_json)

            return ConversationSummary(**parsed)

        except Exception as error:
            print(f"[GeminiProvider] Falling back to local summary. Reason: {error}")
            return self.fallback.generate_summary(state)

    def _build_summary_prompt(self, state: ConversationState) -> str:
        conversation = [
            {"role": message.role, "content": message.content}
            for message in state.messages
        ]

        profile = state.customer_profile.model_dump()

        return f"""
You are generating a structured customer support conversation summary for an SMB.

Business: Bloom Aesthetics Clinic

Rules:
- Use only the provided conversation state.
- Do not invent missing details.
- If a field is unknown, reflect that honestly.
- Return valid JSON only.
- Do not wrap the JSON in markdown.
- Do not include commentary before or after the JSON.

Required JSON schema:
{{
  "customer_intent": "string",
  "key_details_collected": {{}},
  "sop_gaps_identified": [],
  "escalation_required": true,
  "escalation_reason": null,
  "recommended_next_action": "string"
}}

Important:
- The field "escalation_required" must be a JSON boolean: true or false.
- The field "escalation_reason" must be null or a string.
- Do not include extra fields.

Conversation:
{json.dumps(conversation, indent=2)}

Customer profile:
{json.dumps(profile, indent=2)}

SOP gaps:
{json.dumps(state.sop_gaps, indent=2)}

Escalation required:
{state.escalation_required}

Escalation reason:
{state.escalation_reason}
"""

    def _extract_json(self, text: str) -> str:
        text = text.strip()

        if text.startswith("```json"):
            text = text.replace("```json", "", 1).strip()

        if text.startswith("```"):
            text = text.replace("```", "", 1).strip()

        if text.endswith("```"):
            text = text[:-3].strip()

        start = text.find("{")
        end = text.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("No JSON object found in Gemini response.")

        return text[start : end + 1]