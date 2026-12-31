# Learning a team's own bar, so we only surface the unignorable

The need stress-test ([need.md](need.md)) found hunt's output is mostly vitamins with a rare painkiller, and that a generic rank cannot tell a given team which is which. This is the fix: do not rank by our scale, learn the team's *revealed* priority from how they actually behave, and surface a fault only when it clears *their* line and they have missed it.

## The mechanism

1. **Train** a priority profile from the team's public history strictly before a cutoff date: fix commits, their markers (a security tag, a CVE id, a hotfix or out-of-band release, a customer-ticket reference), classified into categories. The profile is per category: how often they fix it, and how often they *escalate* it to a security or out-of-band release. Escalation is the signal of what they treat as unignorable.
2. **Score** hunt's still-open faults against that profile using only each fault's intrinsic mechanism, never the knowledge that it was later fixed.
3. **Surface** only a fault that lands in a category the team escalates and that is still open. Usually the list is empty. A non-empty list is the only thing that would justify a human deciding whether to reach out. The tool never reaches out.

## No leaks

The split is strict and the reason it matters is that the faults we test were, in several cases, fixed by the team after the cutoff, so training on post-cutoff behavior would be training on the answer.

- Train: commits dated before the cutoff only.
- Score: the fault as read from the code at the cutoff.
- Validate: the post-cutoff window, which trains nothing, is used once at the end to check whether the learned bar predicted what the team went on to escalate.

## First result (one product)

Trained on one product's pre-cutoff history, the profile said the team escalates security, access and authorisation, and validation or permission bypasses to security releases, while routine pricing changes are fixed but not escalated. The held-out window confirmed it: the security releases the team cut after the cutoff fell in exactly those categories.

Scoring hunt's still-open faults against that bar surfaced one that clears it: a fault in the same class the team issues security releases for, still unfixed. That is the unignorable-miss case the mechanism is meant to catch, and it caught a real one. The specific fault is held out of this repo; it concerns a live, unfixed issue in a third party, and any disclosure is a separate decision made by a person through a responsible process, not by this tool.

## The lesson that changes the design

The match has to be by *mechanism*, not surface. A first classifier filed the surfaced fault under "pricing", a category the team does not escalate, and would have dropped it. Read by mechanism it is an authorisation or validation bypass, which the team escalates, and the held-out security releases proved the team reads it the same way. So the categoriser must describe a fault the way the team's own taxonomy does. hunt's fault descriptions carry that mechanism; a keyword surface classifier does not. This is the piece to get right before the detector is trustworthy.

## What is still unproven

- One product, one surfaced miss. The real measure is the rate of unignorable misses across many teams, which is also the demand measure from [need.md](need.md).
- The escalation markers (security tag, CVE, hotfix) are a good public proxy for a team's bar, but they are a proxy; a team with sparse history or a private tracker gives a weak signal.
- Time-to-fix is not used as a priority signal here, on purpose: it conflates urgency with how hard the fix was and with who reported it.
