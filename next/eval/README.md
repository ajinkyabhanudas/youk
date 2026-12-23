# What was tested, 2026-12-22

**Start with [`field/`](field/README.md):** six tests on real mistakes from public products. They outweigh the small made-up cases below, and
youk passed none of them.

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

## Do lessons change what gets built? Only when they hold something the model does not know.

See [`trial/`](trial/README.md): with the lesson 7 of 8 agents built the right thing, without it 0 of 14. An earlier lesson that only
stated common sense changed nothing, 0 of 3.

## Can an agent match a lesson from another field? Yes.

24 lessons from unrelated fields (`mem.jsonl`), six planted to match one request each by situation (`truth.json`). A mid-size and a small
model both picked the right one in 6 of 6 cases (`used_*.json`). This shows matching only. The trial above shows that a match is not
yet a benefit.
