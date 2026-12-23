"""Add up the markers' scores per version: python3 tally.py marks_1.json marks_2.json"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

NAMES = {"x": "plain", "y": "one-line nudge", "z": "long method"}
key = json.loads(Path("key.json").read_text())
rubric = Path("rubric.md").read_text()

for name in sys.argv[1:]:
    marks = json.loads(Path(name).read_text())
    total, must, preferred = Counter(), Counter(), Counter()
    for case, letters in key.items():
        keys = [i for i in range(8) if re.search(rf"^{case}\.{i + 1} \[KEY\]", rubric, re.M)]
        for letter, version in letters.items():
            total[version] += sum(marks[case][letter])
            must[version] += sum(marks[case][letter][i] for i in keys)
        preferred[letters.get(marks[case]["prefer"], "tie")] += 1
    print(name)
    for version, label in NAMES.items():
        print(f"  {label}: {total[version]} of 96, must-have {must[version]} of 36, preferred {preferred[version]} of 6")
