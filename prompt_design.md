# Prompt Design Notes

## Stage 1 Status

Stage 1 uses a local deterministic fallback engine. No external LLM is required.

This is intentional because the workflow should remain testable even when an API key is unavailable, expired, or rate-limited.

The assistant is designed as an SOP-driven workflow system, not a general-purpose chatbot.

---

## Core Design Principle

The assistant should only respond from the approved SOP.

If the SOP does not contain the answer, the assistant should not guess. It should escalate to a human team member and log the reason.

This is important for SMB customer communication because unsupported answers can create customer confusion, operational mistakes, or business risk.

---

## Stage 1 Behaviour Rules

The assistant can answer these SOP-covered areas:

- Botox pricing
- Fillers pricing
- Consultation pricing
- Opening hours
- Booking channels
- Cancellation policy

The assistant escalates for:

- Complaint or frustrated sentiment
- Medical question
- Pricing negotiation
- Explicit request for a human
- Out-of-scope question
- More than two unanswered SOP questions

---

## Lead Qualification Logic

The assistant collects three qualification details:

1. Service interest
2. Whether the customer is booking for self or someone else
3. Preferred booking channel

If a customer asks:

    What are your Botox prices?

The system captures:

    service_interest = Botox

So the next question becomes:

    Are you looking to book for yourself or someone else?

This avoids asking redundant qualification questions.

---

## Hallucination Control

Stage 1 uses workflow-level guardrails instead of relying on a free-form model.

The system:

- Loads SOP data from JSON
- Matches supported SOP topics deterministically
- Refuses unsupported questions
- Logs SOP gaps
- Escalates sensitive categories
- Generates summary from stored state

This makes the workflow predictable and easy to test.

---

## Planned Gemini Role

In Stage 2, Gemini will be added as an optional provider.

Gemini will be used for:

- Structured conversation summary generation
- Possibly controlled response polishing

The local fallback engine will remain active so the workflow can still run if Gemini is unavailable.

---

## Production Improvement Ideas

In a production version, I would add:

- LangGraph state graph
- Structured LLM outputs using Pydantic validation
- Retry and fallback handling for model failures
- Langfuse or LangSmith observability
- Larger SOP retrieval using vector search
- Human handoff dashboard
- WhatsApp/email integration
- Automated regression tests for escalation scenarios