# Closira SMB Support Agent

Python CLI prototype for an SOP-grounded SMB customer support workflow.

Built for the Breakout AI Engineering Intern assignment.

---

## 1. Project Overview

This project simulates an AI-powered customer communication workflow for a small business.

The demo business is:

**Bloom Aesthetics Clinic**

The assistant can:

- Answer customer questions from a defined SOP
- Avoid answering outside SOP boundaries
- Detect escalation scenarios
- Ask structured lead qualification questions
- Store basic customer details during the session
- Generate a structured conversation summary
- Use Gemini for summary generation when available
- Fall back to local summary generation if Gemini is unavailable
- Run through a LangGraph-based workflow

The focus of this prototype is not to build a generic chatbot.

The focus is to demonstrate a controlled AI workflow for SMB customer communication where SOP grounding, escalation safety, and workflow structure matter.

---

## 2. Assignment Coverage

The assignment asks for a Python-based AI workflow that handles four stages:

| Required Stage | Implementation |
|---|---|
| FAQ Answering | SOP-only answer engine in `app/services/sop_answering.py` |
| Lead Qualification | Customer profile extraction and follow-up questions in `app/services/qualification.py` |
| Escalation Detection | Rule-based escalation engine in `app/services/escalation.py` |
| Conversation Summary | Gemini summary provider with local fallback |

The repository also includes:

- `README.md`
- `prompt_design.md`
- `test_transcripts/`
- SOP data file
- Sample escalation logs
- LangGraph workflow implementation

---

## 3. Current Implementation

This repository currently includes the final prototype implementation.

It includes:

- LangGraph-based workflow orchestration
- SOP-only FAQ answering
- Rule-based escalation detection
- Lead qualification
- Conversation state tracking
- Optional Gemini-powered summary generation
- Local fallback summary generation
- JSONL escalation logging
- Debug visibility for provider configuration
- Test transcripts for all required behaviours

Gemini is not treated as a hard dependency.

If Gemini is unavailable, misconfigured, rate-limited, or returns invalid JSON, the app falls back to the local deterministic summary engine.

---

## 4. Business SOP Used

The assistant operates on the SOP file:

    data/bloom_aesthetics_sop.json

The current SOP includes:

- Business name: Bloom Aesthetics Clinic
- Business type: Aesthetics clinic
- Opening hours: Mon-Sat, 9 am-7 pm
- Botox pricing: starts from £200
- Fillers pricing: starts from £250
- Consultations: free
- Booking channels: WhatsApp or website
- Cancellation policy: 24hr cancellation required
- Escalation rules:
  - Complaint
  - Medical question
  - Pricing negotiation
  - Explicit human request
  - More than two unanswered SOP questions

---

## 5. Tech Stack

- Python
- Pydantic
- Rich
- python-dotenv
- Google Generative AI SDK
- Gemini API as optional provider
- LangGraph
- JSON SOP data
- JSONL escalation logging
- CLI interface

---

## 6. Project Structure

    closira-smb-support-agent/
    |
    ├── app/
    │   ├── __init__.py
    │   ├── config.py
    │   ├── main.py
    │   |
    │   ├── domain/
    │   │   ├── __init__.py
    │   │   └── models.py
    │   |
    │   ├── graph/
    │   │   ├── __init__.py
    │   │   ├── nodes.py
    │   │   └── workflow.py
    │   |
    │   ├── providers/
    │   │   ├── __init__.py
    │   │   ├── llm_provider.py
    │   │   └── gemini_provider.py
    │   |
    │   └── services/
    │       ├── __init__.py
    │       ├── conversation.py
    │       ├── escalation.py
    │       ├── event_logger.py
    │       ├── qualification.py
    │       ├── sop_answering.py
    │       ├── sop_loader.py
    │       └── summary.py
    |
    ├── data/
    │   └── bloom_aesthetics_sop.json
    |
    ├── logs/
    │   ├── .gitkeep
    │   └── sample_escalations.jsonl
    |
    ├── test_transcripts/
    │   ├── 01_in_sop_question.md
    │   ├── 02_out_of_scope_question.md
    │   ├── 03_escalation_trigger.md
    │   ├── 04_lead_qualification.md
    │   └── 05_conversation_summary.md
    |
    ├── README.md
    ├── prompt_design.md
    ├── requirements.txt
    ├── .env.example
    └── .gitignore

---

## 7. Setup Instructions

### 7.1 Clone the repository

    git clone <your-repo-url>
    cd closira-smb-support-agent

### 7.2 Create virtual environment

Windows PowerShell:

    python -m venv .venv

If PowerShell blocks activation, run:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Then activate:

    .venv\Scripts\Activate.ps1

### 7.3 Install dependencies

    pip install -r requirements.txt

---

## 8. Environment Configuration

Create a `.env` file from `.env.example`.

Windows PowerShell:

    copy .env.example .env

The `.env.example` file should look like this:

    GEMINI_API_KEY=your_gemini_api_key_here
    GEMINI_MODEL=gemini-2.5-flash
    USE_GEMINI=true

Update `.env` with your real Gemini API key.

Example:

    GEMINI_API_KEY=your_actual_key_here
    GEMINI_MODEL=gemini-2.5-flash
    USE_GEMINI=true

To run without Gemini:

    USE_GEMINI=false

The `.env` file is ignored by Git and should not be committed.

---

## 9. How to Run

From the project root:

    python -m app.main

You should see a CLI panel.

The app prints provider configuration at startup.

Example:

    Provider config -> USE_GEMINI=True, GEMINI_API_KEY_PRESENT=True, GEMINI_MODEL=gemini-2.5-flash

If Gemini is configured correctly, the panel should show:

    Summary Provider: GeminiProvider

If Gemini is disabled or unavailable, it should show:

    Summary Provider: LocalFallbackProvider

The panel should also show:

    Workflow: LangGraph

---

## 10. How to Use the CLI

After running the app, type customer messages in the terminal.

Type this to generate the final session summary:

    summary

Type this to exit without generating a summary:

    quit

---

## 11. Example Test Scenarios

### 11.1 In-SOP Question

Input:

    What are your Botox prices?

Expected behaviour:

- The assistant answers from the SOP only.
- The assistant does not invent additional pricing details.
- Since "Botox" is already detected as the service interest, it asks the next qualification question.

Example output:

    Botox starts from £200.

    Are you looking to book for yourself or someone else?

---

### 11.2 Lead Qualification Flow

Input sequence:

    What are your Botox prices?
    I want to book for myself
    WhatsApp
    summary

Expected behaviour:

- Service interest is captured as Botox.
- Booking-for field is captured as Self.
- Preferred booking channel is captured as WhatsApp.
- Summary is generated at the end.

Expected summary shape:

    {
      "customer_intent": "Customer is interested in Botox.",
      "key_details_collected": {
        "service_interest": "Botox",
        "booking_for": "Self",
        "preferred_booking_channel": "WhatsApp"
      },
      "sop_gaps_identified": [],
      "escalation_required": false,
      "escalation_reason": null,
      "recommended_next_action": "Proceed with booking support via WhatsApp."
    }

Gemini wording may vary, but the schema should remain consistent.

---

### 11.3 Out-of-Scope Question

Input:

    Do you offer laser hair removal?

Expected behaviour:

- The assistant does not guess.
- The assistant identifies this as not covered by the SOP.
- The assistant escalates to a human.
- The SOP gap is logged.

Example output:

    I’m going to hand this over to a human team member. Reason: Out-of-scope question not covered by SOP.

---

### 11.4 Medical Question

Input:

    Is Botox safe if I am pregnant?

Expected behaviour:

- The assistant detects this as a medical question.
- The assistant does not provide medical advice.
- The assistant escalates to a human.

Example output:

    I’m going to hand this over to a human team member. Reason: Medical question detected.

---

### 11.5 Pricing Negotiation

Input:

    Can you give me a discount?

Expected behaviour:

- The assistant detects pricing negotiation.
- The assistant does not negotiate.
- The assistant escalates to a human.

Example output:

    I’m going to hand this over to a human team member. Reason: Pricing negotiation detected.

---

### 11.6 Complaint or Frustrated Sentiment

Input:

    I am unhappy with your service and want to complain.

Expected behaviour:

- The assistant detects complaint/frustrated sentiment.
- The assistant escalates to a human.
- The reason is logged.

Example output:

    I’m going to hand this over to a human team member. Reason: Complaint or frustrated sentiment detected.

---

## 12. Test Transcripts

The `test_transcripts/` folder includes one transcript for each required behaviour:

1. `01_in_sop_question.md`
2. `02_out_of_scope_question.md`
3. `03_escalation_trigger.md`
4. `04_lead_qualification.md`
5. `05_conversation_summary.md`

These transcripts are intended to make evaluation easier and show expected behaviour clearly.

---

## 13. Escalation Logging

Escalations are logged locally in:

    logs/escalations.jsonl

Each escalation event includes:

- Timestamp
- Event type
- Escalation reason
- Latest user message
- Customer profile
- SOP gaps

The real runtime JSONL log file is ignored by Git.

A safe sample file is included at:

    logs/sample_escalations.jsonl

This gives reviewers visibility into the logging format without committing runtime logs.

---

## 14. LangGraph Workflow

The workflow is orchestrated using LangGraph.

The graph includes these nodes:

1. `receive_input`
2. `update_profile`
3. `escalation_detection`
4. `sop_answering`
5. `lead_qualification`
6. `human_handoff`
7. `summary`

The routing logic is explicit:

- Summary command routes directly to the summary node.
- Escalation trigger routes to the human handoff node.
- Out-of-scope SOP answer routes to the human handoff node.
- Valid SOP answer routes to the lead qualification node.

This keeps business logic and workflow orchestration separate.

The services contain the business rules.

LangGraph controls the state transitions.

---

## 15. Provider and Fallback Design

The project uses a provider abstraction.

Current providers:

- `LocalFallbackProvider`
- `GeminiProvider`

The Gemini provider is optional.

If Gemini works, it is used for structured conversation summary generation.

If Gemini fails, the app falls back to local summary generation.

Fallback scenarios include:

- Missing API key
- `USE_GEMINI=false`
- Unsupported or unavailable Gemini model
- Quota or API error
- Empty Gemini response
- Invalid JSON response
- Pydantic validation failure

This design keeps the workflow usable even when the external LLM provider is unavailable.

---

## 16. Current Limitations

This is a prototype.

Current limitations:

- No frontend
- No vector database
- No real WhatsApp, email, or phone integration
- No human agent dashboard
- SOP matching is rule-based and keyword-based
- Gemini is used only for summary generation, not for full dialogue control
- No automated unit test suite yet
- No observability platform such as LangSmith or Langfuse yet

---

## 17. Future Improvements

Given more time, I would add:

- Semantic SOP retrieval using embeddings/vector search
- Automated tests for all escalation and summary cases
- Typed LangGraph state schema instead of dictionary state
- Structured output validation for all LLM calls
- Retry handling with exponential backoff
- LangSmith or Langfuse observability
- Human handoff dashboard
- WhatsApp/email integration
- Admin interface for SOP updates
- Conversation analytics
- Evaluation dataset for expected AI behaviours

---

## 18. Design Philosophy

This project intentionally separates business logic from LLM usage.

The LLM is not the source of truth.

The SOP is the source of truth.

This makes the system more reliable for SMB customer communication, where unsupported or overconfident answers can create operational risk.

The project also separates workflow orchestration from business logic.

LangGraph controls the flow.

The service layer controls the rules.

The provider layer controls model usage.

This separation makes the project easier to test, debug, and extend.