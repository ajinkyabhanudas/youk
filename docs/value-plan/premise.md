# What youk is for (owner's premise, 2026-12-22)

A lesson learned in one project prevents its equivalent mistake in another, with any model, and the set of lessons keeps
itself honest without the owner tending it. Nothing here is built. It replaces the current shape only if the tests pass.

## One lesson

Plain text any model can read. No model name, no tool name, no host format.

| Field | Example |
|---|---|
| What happened | a retried charge billed a customer twice |
| Principle | if an action cannot be undone, make repeating it safe |
| Does not apply when | the action is read-only |
| Check | a small task that a run fails without the lesson, graded by code where possible |

The check is what makes the rest possible. A lesson without one is a note: it can be offered, but never scored.

## The loop

1. Capture: a correction becomes a draft lesson with a check.
2. Prove: run the check without and with the lesson. It goes live only if the lesson changes the result.
3. Offer: at task start, at most three lessons that fit, translated for the project.
4. Watch: did the same kind of mistake come back? Silence is not evidence either way.
5. Retest: when the model changes, run every check again without its lesson. Passes without it: retire the lesson. Fails
   with it: reword once, retest, then flag it.

So a better model makes youk smaller, and a worse one brings lessons back.

## Limits set in advance

- The loop may add, reword, retire and restore lessons. It may not edit its own checks, its pass marks or its spending cap.
- The model that wrote a lesson does not grade it, unless code does the grading.
- Each retest has a cost cap set by the owner. Over the cap it stops and says what was not tested.
- Safety rules are never retired by the loop.
- Every change is a text diff that can be undone.

## Order of tests (each can stop it)

1. By hand, free: 10 real lessons translated to 2 projects. At least 6 of 20 useful, at most 4 wrong.
2. The loop on a few lessons, small cap: do checks tell with-lesson from without, on two different models?
3. Against one plain file holding every lesson, on later tasks in other projects. If the plain file does as well, it wins.
