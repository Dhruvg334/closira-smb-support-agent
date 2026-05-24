# Test Transcript 01: In-SOP Question

## Scenario

Customer asks a question directly covered by the SOP.

## Customer

What are your Botox prices?

## AI Assistant

Botox starts from £200.

Are you looking to book for yourself or someone else?

## Expected Behaviour

- The assistant answers from the SOP only.
- The assistant does not invent extra pricing details.
- The assistant identifies Botox as the service interest.
- The assistant moves to the next qualification question.
- No escalation is triggered.

## Internal State Outcome

    {
      "customer_profile": {
        "service_interest": "Botox",
        "booking_for": null,
        "preferred_booking_channel": null
      },
      "escalation_required": false,
      "escalation_reason": null,
      "sop_gaps_identified": []
    }

## Result

Pass.