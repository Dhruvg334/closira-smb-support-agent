# Test Transcript 04: Lead Qualification

## Scenario

Customer asks an SOP-covered question and then provides qualification details.

## Customer

What are your Botox prices?

## AI Assistant

Botox starts from £200.

Are you looking to book for yourself or someone else?

## Customer

I want to book for myself.

## AI Assistant

Noted.

What is your preferred booking channel: WhatsApp or website?

## Customer

WhatsApp.

## AI Assistant

Noted.

## Expected Behaviour

- The assistant answers from SOP.
- The assistant captures service interest as Botox.
- The assistant captures booking-for as Self.
- The assistant captures preferred booking channel as WhatsApp.
- The assistant asks only the missing qualification questions.
- No escalation is triggered.

## Internal State Outcome

    {
      "customer_profile": {
        "service_interest": "Botox",
        "booking_for": "Self",
        "preferred_booking_channel": "WhatsApp"
      },
      "sop_gaps_identified": [],
      "escalation_required": false,
      "escalation_reason": null
    }

## Result

Pass.