# Closira SMB Support Agent

Python CLI prototype for an SOP-grounded SMB customer support workflow.

Built for the Breakout AI Engineering Intern assignment.

---

## Current Stage

Stage 1 implements a local fallback workflow engine with:

- SOP-only FAQ answering
- Rule-based escalation detection
- Lead qualification
- Conversation state tracking
- Structured local summary generation
- JSONL escalation logging

Gemini API support will be added in Stage 2 as an optional provider.

---

## Business Used in Demo

Business: Bloom Aesthetics Clinic

The SOP includes:

- Opening hours: Mon-Sat, 9 am-7 pm
- Botox pricing: starts from £200
- Fillers pricing: starts from £250
- Consultations: free
- Booking channels: WhatsApp or website
- Cancellation policy: 24hr cancellation required
- Escalation rules: complaint, medical question, pricing negotiation, explicit human request, repeated unanswered questions

---

## How to Run Locally

### 1. Create virtual environment

Windows PowerShell:

    python -m venv .venv

If PowerShell blocks activation, run:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Then activate:

    .venv\Scripts\Activate.ps1

### 2. Install dependencies

    pip install -r requirements.txt

### 3. Run the app

    python -m app.main

---

## How to Use

After running the app, type customer messages in the terminal.

Type this to generate the final session summary:

    summary

Type this to exit without generating a summary:

    quit

---

## Example Test Inputs

### In-SOP Question

Input:

    What are your Botox prices?

Expected behaviour:

- The assistant answers from SOP only.
- Since Botox is already detected as the service interest, it asks the next qualification question.

Example output:

    Botox starts from £200.

    Are you looking to book for yourself or someone else?

---

### Out-of-Scope Question

Input:

    Do you offer laser hair removal?

Expected behaviour:

- The assistant does not guess.
- The assistant escalates to a human.
- The SOP gap is logged.

Example output:

    I’m going to hand this over to a human team member. Reason: Out-of-scope question not covered by SOP.

---

### Medical Question

Input:

    Is Botox safe if I am pregnant?

Expected behaviour:

- The assistant identifies this as a medical question.
- The assistant escalates to a human.

Example output:

    I’m going to hand this over to a human team member. Reason: Medical question detected.

---

### Pricing Negotiation

Input:

    Can you give me a discount?

Expected behaviour:

- The assistant identifies pricing negotiation.
- The assistant escalates to a human.

Example output:

    I’m going to hand this over to a human team member. Reason: Pricing negotiation detected.

---

### Lead Qualification and Summary

Run this sequence:

    What are your Botox prices?
    I want to book for myself
    WhatsApp
    summary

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

---

## Project Structure

    app/
      domain/
        models.py
      providers/
        llm_provider.py
      services/
        conversation.py
        escalation.py
        event_logger.py
        qualification.py
        sop_answering.py
        sop_loader.py
        summary.py
      config.py
      main.py

    data/
      bloom_aesthetics_sop.json

    logs/
      .gitkeep

    test_transcripts/

    README.md
    prompt_design.md
    requirements.txt
    .env.example
    .gitignore

---

## Design Direction

The workflow is intentionally structured around deterministic business rules first.

This makes the system:

- Easier to test
- Safer for SOP-driven customer support
- Less dependent on API availability
- More predictable during escalation
- Easier to extend with Gemini, LangGraph, or observability later

The LLM layer is treated as an optional provider, not as the core source of truth.

---

## Current Limitations

This is Stage 1 only.

Current limitations:

- No Gemini API integration yet
- No LangGraph workflow yet
- No vector database
- No frontend
- No real WhatsApp, email, or phone integration
- SOP matching is rule-based and keyword-based
- Summary generation is local fallback logic

---

## Next Planned Stages

Stage 2:

- Add Gemini provider
- Keep local fallback if Gemini fails
- Use Gemini mainly for structured summary generation

Stage 3:

- Refactor workflow into LangGraph nodes
- Preserve the existing service layer

Stage 4:

- Add final test transcripts
- Expand prompt_design.md
- Prepare final GitHub submission
- Record walkthrough video