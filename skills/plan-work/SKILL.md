---
name: plan-work
description: Use before any new ticket, including an epic, multi-step change or investigation, to draft a one-page plan, get the goal approved, walk decisions one at a time, and hand the work to your tracker. Not for writing ticket text itself.
---

# Plan Work

Use a short plan to make the goal, decision owner, trade-offs and delivery steps explicit before work enters a ticket queue. The plan is ready when the approver accepts the goal, chooses an approach, and knows the checks that will show whether it worked.

## Steps

1. **Name the goal and the people.** Write the goal in one sentence. Name the approver: the one person who signs off the goal and the result (the Accountable role in the RACI matrix, a table of Responsible, Accountable, Consulted and Informed roles). Name the people to consult before the decision and the people to inform after it, or write `none`. Stop if the goal or the approver is missing.
2. **Check the cause first.** If the problem or its cause is unknown, frame and test it with `solve` before planning a solution. If the work builds something new or changes behavior, agree the design first: [references/design-before-building.md](references/design-before-building.md).
3. **Size the oracle upside.** For model or analysis work, assume a perfect model (an _oracle_: it knows the true value) and compute the impact it would bring. This is the upper bound of the impact any real model can bring. Stop, or pick another goal, if the oracle upside does not pay for the work. See [Oracle Sizing](#oracle-sizing).
4. **Draft the one-page plan.** Use [references/plan.md](references/plan.md). Build it with `make-report` when the approver will read it outside the chat.
5. **Compare alternatives.** For every option, state its cost, risk and what happens if nothing changes. Recommend one and explain why.
6. **Walk decisions one at a time.** For each decision, give the gist, your recommendation and the named alternatives in `debrief`'s “Decision asks” format.
7. **Record the answers.** Add the approver's answer and the date to the plan. Keep open decisions marked with their owner.
8. **Hand off to your tracker.** After approval, turn the plan's steps and checks into the work items your team uses. Put the goal first, then one item per step.

## Oracle Sizing

The oracle upside is the impact under perfect predictions minus the impact under the current method. A real model only gets a share of it, so if the full upside is too small, no model is worth building.

1. Write the impact formula in words, for example "saved cost = units × cost per unit of forecast error avoided".
2. Plug in the oracle: replace the prediction with the observed value on past data.
3. Plug in the current method on the same data.
4. Subtract, and compare the gap with the cost of the work.
5. Write go or no-go, with the numbers, in the plan.

Use it also for:

- **A derived parameter with no ground truth.** Put the oracle bound on the decision the parameter feeds: if even a perfect estimate moves that decision too little, do not estimate it more finely.
- **Model and feature selection.** Give the oracle one feature or input at a time (its true future value). Drop any candidate whose oracle gain is too small to pay for itself; a real version gains less.

## Rules

- Check every number before writing it. Label unchecked numbers as hypotheses.
- Give every step one owner, a date and its anchor. The step owner is the Responsible role.
- State what is out of scope.
- Keep the plan to one page. Link to supporting detail instead of copying it.

## Verify

- Every alternative has a cost and a risk.
- Every open decision has an answer, or the plan names who decides it.
- Every step maps to a work item after approval.
- The done checks are pass-or-fail and can be verified by another reader.
