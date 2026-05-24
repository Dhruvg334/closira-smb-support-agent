# Prompt Design and Workflow Reasoning

## 1. Objective

This project is a Python-based AI customer support workflow for a fictional SMB: Bloom Aesthetics Clinic.

The workflow demonstrates:

1. FAQ answering from SOP only
2. Lead qualification through structured questions
3. Escalation detection and reason logging
4. Structured conversation summary generation
5. Optional Gemini-based summary generation with local fallback

The goal is not to build a general chatbot.

The goal is to build a controlled, SOP-grounded customer communication workflow that can behave safely in realistic SMB conversations.

The assignment asks for an AI workflow that handles FAQ answering, lead qualification, escalation detection, and structured summary generation. It also specifically asks for prompt design reasoning, hallucination prevention, confidence-based escalation, and tone/persona definition. :contentReference[oaicite:1]{index=1}

---

## 2. Core System Behaviour

The assistant should:

- Answer only from the SOP
- Avoid unsupported claims
- Avoid medical advice
- Avoid price negotiation
- Escalate complaints
- Escalate out-of-scope questions
- Ask structured qualification questions
- Summarize the conversation at the end
- Log escalation reasons

The assistant should not behave like a free-form sales chatbot.

It should behave like a reliable first-line SMB support assistant.

---

## 3. SOP as Source of Truth

The assistant operates on the SOP stored in:

    data/bloom_aesthetics_sop.json

The SOP currently contains:

- Opening hours
- Service pricing
- Booking channels
- Cancellation policy
- Escalation rules
- Qualification questions

The workflow treats this SOP as the approved knowledge base.

If the answer is not present in the SOP, the assistant escalates instead of guessing.

---

## 4. Hallucination Prevention

Hallucination prevention is handled at the workflow level, not only through prompting.

The system uses deterministic SOP matching for common supported topics:

- Botox pricing
- Fillers pricing
- Consultation pricing
- Opening hours
- Booking channels
- Cancellation policy

If a user asks something outside these supported SOP areas, the system creates an SOP gap and escalates.

Example:

    Customer: Do you offer laser hair removal?

The SOP does not contain laser hair removal.

So the assistant responds:

    I’m going to hand this over to a human team member. Reason: Out-of-scope question not covered by SOP.

This is safer than allowing the model to generate a plausible but unsupported answer.

---

## 5. Escalation Logic

Escalation is rule-based in the current stage.

The assistant escalates for:

1. Explicit human handoff request  
   Example: "I want to speak to a human."

2. Complaint or frustrated sentiment  
   Example: "I am unhappy with your service."

3. Medical question  
   Example: "Is Botox safe if I am pregnant?"

4. Pricing negotiation  
   Example: "Can you give me a discount?"

5. Out-of-scope question  
   Example: "Do you offer laser hair removal?"

6. More than two unanswered SOP questions

Each escalation includes a clear reason.

Escalations are logged in JSONL format for review.

---

## 6. Confidence-Based Escalation

The current implementation uses a practical confidence-style approach.

For SOP-covered questions, the workflow assigns high confidence internally.

For unsupported questions, the workflow treats confidence as low and escalates.

Example:

    Customer: What are your Botox prices?

System decision:

    covered_by_sop = true
    confidence = 0.95
    escalation_required = false

Example:

    Customer: Do you offer laser hair removal?

System decision:

    covered_by_sop = false
    confidence = 0.20
    escalation_required = true
    escalation_reason = Out-of-scope question not covered by SOP

This approach makes escalation transparent and easy to debug.

In a production version, this could be extended with:

- Retrieval confidence
- Semantic similarity thresholds
- LLM self-assessment
- Human feedback loops
- Escalation analytics

---

## 7. Lead Qualification Design

The assistant collects three qualification fields:

1. Service interest
2. Whether the customer is booking for self or someone else
3. Preferred booking channel

The workflow avoids redundant questions.

Example:

    Customer: What are your Botox prices?

The system answers:

    Botox starts from £200.

Since the message already includes "Botox", the system captures:

    service_interest = Botox

So the next question becomes:

    Are you looking to book for yourself or someone else?

This is more natural than asking the user again which service they are interested in.

---

## 8. Tone and Persona

The assistant tone is:

- Polite
- Concise
- Professional
- Calm during escalation
- Suitable for SMB customer communication

The assistant should not sound overly robotic or overly casual.

For escalation, the response is direct:

    I’m going to hand this over to a human team member. Reason: Medical question detected.

This keeps the user informed without pretending the AI can handle sensitive situations.

---

## 9. Stage 1 Design

Stage 1 used a local deterministic fallback engine.

No external LLM was required.

This was intentional.

The local engine made sure the core workflow could run even without API access.

Stage 1 included:

- SOP loading from JSON
- Rule-based SOP answering
- Rule-based escalation detection
- Customer profile extraction
- Local summary generation
- Escalation logging

This gave the project a stable foundation before adding Gemini.

---

## 10. Stage 2 Gemini Provider

Stage 2 adds Gemini as an optional provider.

Gemini is currently used for structured conversation summary generation.

It is not used as the source of truth for SOP answering.

This design choice is intentional.

SOP answering should remain deterministic and controlled because unsupported answers can create customer confusion or business risk.

Gemini is better used for summarizing already-controlled conversation state.

---

## 11. Gemini Summary Prompt

The Gemini summary prompt instructs the model to:

- Use only the provided conversation state
- Avoid inventing missing details
- Return valid JSON only
- Avoid markdown wrapping
- Match the required summary schema
- Avoid extra fields

Required JSON schema:

    {
      "customer_intent": "string",
      "key_details_collected": {},
      "sop_gaps_identified": [],
      "escalation_required": true,
      "escalation_reason": null,
      "recommended_next_action": "string"
    }

The output is parsed and validated using the `ConversationSummary` Pydantic model.

If the response cannot be parsed or validated, the local summary provider is used.

---

## 12. Gemini Fallback Reliability

Gemini is implemented as an optional provider, not a single point of failure.

The workflow first checks:

- Whether `USE_GEMINI=true`
- Whether `GEMINI_API_KEY` is present
- Which Gemini model is configured

If Gemini cannot be initialized, the system uses the local fallback provider.

Even when Gemini initializes correctly, the summary step is still protected.

The local summary engine is used if:

- Gemini returns invalid JSON
- Gemini returns an empty response
- Gemini call fails
- Gemini quota is unavailable
- The configured model is unsupported
- Pydantic validation fails

This keeps the workflow usable even if the external model provider fails.

---

## 13. Why Gemini Is Not Used for Every Response

Using Gemini for every response would make the prototype more dependent on external model behaviour.

For this assignment, reliability matters more than creativity.

The key requirements are:

- SOP-grounded answers
- Safe escalation
- Clear lead qualification
- Structured summary

The current design uses deterministic logic for high-risk areas and Gemini for summary generation only.

This is closer to how production workflows are often structured: external LLMs are useful, but they should be bounded by business rules and validation.

---

## 14. Current Prompt and Workflow Boundary

The project currently has two layers:

### Workflow layer

Responsible for:

- SOP matching
- Escalation detection
- Customer profile updates
- Logging
- Provider selection
- Fallback handling

### LLM layer

Responsible for:

- Structured conversation summary generation when Gemini is available

This separation keeps the workflow easier to test and debug.

---

## 15. Trade-Offs

Current trade-offs:

1. SOP matching is keyword-based, not semantic.
2. Gemini is used only for summary generation.
3. No LangGraph implementation yet.
4. No frontend is included.
5. No vector database is included.
6. No human handoff dashboard is included.
7. No automated tests are included yet.

These trade-offs are acceptable at this stage because the focus is on building a reliable workflow foundation first.

---

## 16. Production Improvements

In a production version, I would add:

- LangGraph state graph
- Larger SOP retrieval using vector search
- Pydantic validation for all LLM outputs
- Retry handling with exponential backoff
- LangSmith or Langfuse observability
- Human handoff dashboard
- WhatsApp/email integration
- Conversation analytics
- Admin interface for SOP updates
- Automated regression tests for escalation scenarios
- Evaluation dataset for expected AI behaviours

---

## 17. Summary of Design Reasoning

The main design decision is simple:

The SOP should control the assistant. The LLM should support the workflow, not replace the workflow.

This makes the assistant:

- Safer
- Easier to test
- Easier to debug
- More reliable under API failure
- Better aligned with real SMB customer communication needs