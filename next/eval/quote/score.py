"""Score test 15 from results.json. A change counts as caught when both markers say so."""
import json
from pathlib import Path

changes = [h for c in json.loads(Path(__file__).with_name("results.json").read_text()) for h in c["changes"]]
money = sum(h["amount"] or 0 for h in changes)


def report(name, caught):
    share = sum(h["amount"] or 0 for h in caught) / money
    print(f"{name:14} {len(caught)}/{len(changes)} = {len(caught) / len(changes):.0%}   money {share:.0%}")


for arm in ("youk", "plain", "checklist"):
    report(arm, [h for h in changes if all(h["marks"][arm])])
report("youk or plain", [h for h in changes if all(h["marks"]["youk"]) or all(h["marks"]["plain"])])
