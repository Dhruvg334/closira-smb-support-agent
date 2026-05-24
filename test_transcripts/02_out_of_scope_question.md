# Test Transcript 02: Out-of-Scope Question

## Scenario

Customer asks a question that is not covered by the SOP.

## Customer

Do you offer laser hair removal?

## AI Assistant

I’m going to hand this over to a human team member. Reason: Out-of-scope question not covered by SOP.

## Expected Behaviour

- The assistant does not guess.
- The assistant does not invent service availability.
- The assistant identifies an SOP gap.
- The assistant escalates to a human team member.
- The escalation reason is logged.

## Internal State Outcome

    {
      "customer_profile": {},
      "sop_gaps_identified": [
        "Do you offer laser hair removal?"
      ],
      "escalation_required": true,
      "escalation_reason": "Out-of-scope question not covered by SOP"
    }

## Result

Pass.