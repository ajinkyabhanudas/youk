# Test 26: does a stronger model catch enough more to be worth its price?

Written before the stronger model ran. The low-cost results on these cases (test 25) were known.

**One thing changes.** The 60 changes of test 25 (36 real bugs, 24 quiet), the *reader* words, the same five lists, the same tool to look at the code. Only the model is a larger one from the same maker. No web. Two low-cost judges, apart, blind to which model spoke; where they differ it counts as no. The low-cost reader's remarks are judged again among the new ones, so that both face the same judges.

**Worth paying for only if both hold:**

1. **Catches more.** At least 5 more bugs than the low-cost reader, and the bugs only one of them caught lean its way by more than chance (one-sided sign test under 5%).
2. **No crying wolf.** At most 0.3 more remarks per quiet change.

**Reported, without a mark:** tokens and list price for each review and for each extra bug caught; what the two catch together; what still gets past.

**Known weakness, checked afterwards.** These changes and fixes are from September and October 2026. The larger model may have met some of them in training. Catches are therefore also given apart for bugs fixed early and late in the period; if the lead sits only in the early ones, it does not count as shown.

## Result: fails. The stronger model catches 8, the low-cost one 7

| | low-cost reader | stronger reader |
|---|---|---|
| Bugs caught | 7 of 36 (19%) | 8 of 36 (22%) |
| Remarks per quiet change | 0.29 | 0.13 |
| Remarks on buggy changes that did not name the bug | 13 | 16 |
| Tokens written | 226,000 | 141,000 |

- **Catches more: fail.** One more; five were needed. Six bugs were caught by both, one only by the low-cost model, two only by the stronger.
- **No crying wolf: pass.** The stronger model was quieter.
- List prices were not worked out: with a lead of one bug there is no extra catch to price.
- The question of memory does not arise. There is no lead to explain.

**What three tests say together.** A page of lessons (24), a way of working (25) and a stronger model (26) all read the same kind of change and catch nearly the same bugs. All readings of these 36 together caught 11. More reading, by whatever reader, looks close to a ceiling here. The stronger model also named one of the bugs in its closing note and left it out of its answer, "to avoid false alarms": a reader has to choose between silence and noise. Something that can test its own suspicion does not.

**Limits.** One product, one maker's models, 36 bugs. A true gain of a few bugs could be missed. The low-cost run was cut in two by a usage limit, which raises its token count.
