# Test Transcript 03: Escalation Trigger

## Scenario

Customer expresses frustration and makes a complaint.

## Customer

I am unhappy with your service and want to complain.

## AI Assistant

I’m going to hand this over to a human team member. Reason: Complaint or frustrated sentiment detected.

## Expected Behaviour

- The assistant detects complaint or frustrated sentiment.
- The assistant does not try to resolve the complaint independently.
- The assistant escalates to a human team member.
- The escalation reason is logged.

## Internal State Outcome

    {
      "customer_profile": {},
      "sop_gaps_identified": [],
      "escalation_required": true,
      "escalation_reason": "Complaint or frustrated sentiment detected"
    }

## Result

Pass.