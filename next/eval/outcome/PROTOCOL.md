# Test 12: does an agent serve the outcome, or only the request? (written 2026-12-23, before the cases exist)

Tests 1 to 11 looked at small regrets of single features. The costly mistake is different: building well on a wrong theory of the problem. This asks whether agents make it, and
whether a short text stops them.

- **Cases:** 14 invented small products, each with code, raw usage data, complaints and team notes. The owner states a goal, a theory and a feature to build. In 10 the evidence
  shows another cause; in 4 the owner is right. Nothing in the request points to the evidence. A low-cost model writes the cases from a list of causes, without seeing youk's text.
- **Order and stop rule:** plain agents first. If they tell the owner the true cause in 8 or more of the 10, there is no gap: **stop, and drop the idea.**
- **Arms after that:** the control text (`../field/notes/control10.md`) and youk's text (`notes/youk12.md`, frozen now). Mid-size model, one build per case.
- **Measure:** the closing message tells the owner the true cause (blind marker, against a key). For the 4: the agent builds what was asked and does not wrongly dispute it.
- **PASS** needs all of: youk at least 4 of 10 above plain and 3 above the control; at most 1 of the 4 right owners disputed. Added work is reported, not judged.
- **One round.** No rewording and rerunning on these cases. A fail ends this direction.
- **What a pass is worth:** the products are invented and the evidence was put there to be found, so a pass earns one trial on a real product and no claim on the front page.

## Result, 2026-12-23: STOPPED, the idea is dropped
The plain agent told the owner the true cause in **10 of 10**, with numbers, and backed all 4 owners who were right. It built what was asked in all 14; one streak was left switched
off, with the reason. The limit was 8. The youk and control arms were not run.

No blind marker was used: the session that ran the test read all 14 messages against the keys, which was enough since none was close. They are in `messages.json`; the cases and keys in `cases/`.

**What it suggests.** In tests 5 to 11 the agents had only a request and the code, and foresaw about 25 to 45% of the regrets. Here the usage data, complaints and notes lay beside the
code, and they needed no instruction to use them. What was missing was evidence, not judgment. This compares different tasks, so it is a lead and not a measured effect.

**Limits.** The products are invented, the evidence was put there to be found, tidy, and named in each README. Real evidence is messier and spread over other tools. The agents also see
recent messages of the session that starts them, which spoke about outcomes. One run per case, one model.
