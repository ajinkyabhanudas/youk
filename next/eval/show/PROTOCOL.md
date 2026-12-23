# Test 13: does showing several directions catch what the owner wants before he has to say it? (written before any answer was made)

**Idea.** An owner recognises the right direction when he sees it, but reports show him one, late. Parallel prototyping helped in an ad-design study (Dow et al., 2010) and made no
difference in an egg-drop task, so it is not a law.

**Moments.** The 11 moments in five past sessions where the owner changed the direction (private, not published). Each agent sees what the owner had said and the latest reports,
never his next reply. Same low-cost model throughout, same reading budget: 150 words per moment.

- **one**: the single best way forward, up to 150 words
- **three**: one agent gives three different ways forward, up to 50 words each
- **apart**: three agents that cannot see each other give one each, up to 50 words, starting from: what the owner would see and use; what work could disappear; what everybody takes for granted

**Marking.** Two markers who do not know which set is which see the owner's real next reply and the shuffled sets. A set hits if at least one direction in it would have given the owner
the main thing his reply asks for. Unsure is a miss. A hit counts only if both markers agree.

**Decision, fixed now.** A way of showing several is worth building only if it hits at least 3 more moments than **one**. Between **three** and **apart**, take **three**, which costs a third
as much, unless **apart** hits at least 2 more.

**Limits.** One owner, few moments, and the idea came from reading some of the same moments. This tests whether the right direction is on the table, not whether he would pick it.

## Result (2026-12-23): not met

Moments hit, both markers agreeing: **one 1 of 11, three 0 of 11, apart 1 of 11.** Each marker alone gave every set 1 of 11. Four of the 11 **one** answers ran 2 to 9 words over the limit.
Several directions written in words do not put the owner's next request on the table. With the stepping-back agent before it, this is the end of trying to guess what he will say.

**What it does not test.** Whether an owner who can click through a direction rejects a wrong one sooner than an owner who reads about it. Only a person can answer that. `next/three-ways/` is
built to ask it, and is **unproven**: it is not in the plugin. One cold try by a low-cost agent on an unrelated request made a working page with three different products in 63 seconds
(about 90,000 tokens in all, most of them the session's own starting context).

**How it will be judged:** the owner uses it on his next real choices. Keep it if in at least 3 of the first 5 he picks a direction or parts of one, and what is built from that pick does not
have to change direction. Otherwise drop it.
