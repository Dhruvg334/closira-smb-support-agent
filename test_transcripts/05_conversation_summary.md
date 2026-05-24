# Test Transcript 05: Conversation Summary

## Scenario

Customer completes a short lead qualification flow and asks for a summary.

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

## Customer

summary

## AI Assistant

    {
      "customer_intent": "Customer is interested in Botox and wants to book for themselves via WhatsApp.",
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

## Expected Behaviour

- The assistant produces a structured summary.
- The summary includes customer intent.
- The summary includes qualification details.
- The summary includes SOP gaps.
- The summary includes escalation status.
- The summary includes recommended next action.

## Note

When Gemini is enabled, exact wording may differ slightly. The expected requirement is that the JSON schema and meaning remain consistent.

## Result

Pass.