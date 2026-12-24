# Test 15: can the change be named before the quote goes out? (written before any case was seen)

**Claim.** From the brief alone, youk names the changes a client will later pay for, or refuse to pay for, so they can be asked about, priced or ruled out in the quote. It should hold outside software.
**Cases.** Real public contracts whose later change orders are on record with reasons and amounts, collected by an agent that has not seen the prompt. At least a third are not building work.
**Arms.** `youk`: one mid-size model gets `PROMPT.md` and the scope as known on the day of award, nothing else, once. `checklist`: five usual suspects for that kind of work, written by an agent that sees only the names of the kinds. It stands for the generic list anybody can download.
**Marking.** Two markers who do not know which list is which decide for every real change and every list: would asking those questions or adding those lines have put THIS change on the table before signing? Same subject in general terms is not enough. A change counts as caught when both say yes.
**Pass mark.** `youk` catches at least 50% of the real changes and at least 15 points more than `checklist`. The share of the money caught is reported beside it.
**Known limits.** Some changes nobody could foresee. A model may have read these documents, which is why small places were chosen. Catching a change is not the same as getting paid for it.

**Added after collecting, before any answer was written.** 17 contracts, 9 building and 8 not, with 44 real changes, 5 of them hidden conditions. Every one was read in the original council papers. A third arm, `plain`: the same model and brief, asked only "What five changes is this client most likely to come back with?". youk should beat it by 10 points to be worth using. Each agent answers eight or nine cases in one go, in both arms, to save work.

## Result: fail

| Arm | Real changes caught (of 44) | Share of the $1.0m in changes |
|---|---|---|
| youk's prompt | 17, 39% | 54% |
| the plain question | 19, 43% | 59% |
| generic checklist | 7, 16% | 34% |

- **youk's prompt is worth nothing over the plain question.** It needed 50% and 10 points more than plain. It got 39% and 4 points less. It is dropped.
- **Asking about this job, before the quote, does beat a checklist**, by 27 points with the plain question. No pass mark was set for that, so it is a lead, not proof.
- **One warning in five came true** (17 of 85, plain). The rest may be sensible and simply not have happened, but a person has to read them.
- Asking twice, once each way, caught 22 of 44 and 62% of the money. That was worked out afterwards, from the same cases.
- The markers were models, agreed on 97% of the decisions, and saw 17 US public contracts. The briefs were summaries written by the agents that had also read the changes.
- It says nothing yet about whether a quote changes or anybody gets paid. The page in `page/` measures that on the user's own jobs.

`results.json` holds every case, source, answer and mark; `score.py` prints the table.
