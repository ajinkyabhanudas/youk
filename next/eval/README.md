# What was tested, 2026-12-22

One run each, on six made-up feature requests (`cases.md`). Small samples: a direction, not proof.

## Does a prompt make better plans? No.

Three versions of one model planned all six: plain, a one-line nudge, and a 670-word method. A separate model that saw no
plan wrote the marking sheet (`rubric.md`). Two models marked the shuffled plans (`blind.md`, `marks_*.json`).

| | Plain | One-line nudge | Long method |
|---|---|---|---|
| Points covered, of 96 (marker 1 / 2) | 74 / 72 | 80 / 79 | 77 / 72 |
| Must-have points, of 36 | 33 / 32 | 36 / 35 | 32 / 30 |
| Preferred, of 6 | 1 / 0 | 1 / 3 | 4 / 3 |

The long method was dropped and the skill now uses the nudge. In `key.json`: x plain, y nudge, z long method.
Run `python3 tally.py marks_1.json marks_2.json` in this folder to recompute.

## Do lessons carry over to other fields? Yes, in this small test.

24 lessons from unrelated fields (`mem.jsonl`), six of them planted to match one request each by situation (`truth.json`).
The agent ran the real skill and script. Both a mid-size and a small model used the right lesson in 6 of 6 cases, and
turned it into a named field or step (`used_*.json`). They also used 4 and 7 lessons that were not planted; most fit, a few added little.

Limits: the same person wrote the lessons, the matches and the skill, and the lessons were written to be clear. Not tested:
lessons written during real work, a store of hundreds, or whether the resulting features do better.
