"""Recompute the within-setting pair counts in Beyond the Answer (Python 3).

scores.csv contains the answer and joint columns to one decimal place from
CiteVQA Table 2, PDF p. 7, https://arxiv.org/pdf/2605.12882v2
DocAttriBench Table 5, PDF p. 12, https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf
Never compare across settings. Exclude any displayed tie. No model calls.
"""
from csv import DictReader
from collections import defaultdict, Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path

settings = defaultdict(dict)
with Path(__file__).with_name("scores.csv").open(encoding="utf-8") as f:
    for row in DictReader(f):
        key = row["study"], row["condition"]
        name = row["model"]
        assert name not in settings[key]
        settings[key][name] = (Decimal(row["answer"]), Decimal(row["joint"]), row["group"])
assert len(settings) == 11

def compare(models, min_gap=0, zero_shot=False):
    selected = [m for m in models.values() if not zero_shot or m[2]=="zero-shot"]
    counts = Counter()
    for (a,j,g),(b,k,h) in combinations(selected,2):
        if a==b or j==k or abs(a-b)<min_gap:
            continue
        counts["eligible"] += 1
        counts["reversed"] += int((a-b)*(j-k)<0)
    return counts

def show(c):
    n, d = c["reversed"], c["eligible"]
    return f"{n}/{d} ({100*n/d:.1f}%)"

winners = []
for key, models in settings.items():
    assert len(models)==(20 if key[0]=="CiteVQA" else 19)
    print(*key, show(compare(models)), "gap >= 5:", show(compare(models,5)))
    if key[0]=="DAB":
        print("  zero-shot:",show(compare(models,zero_shot=True)))
    leaders = []
    for index in (0,1):
        best = max(t[index] for t in models.values())
        leaders.append([m for m,t in models.items() if t[index]==best])
    print("  Answer and joint leaders", leaders)
    if key[0]=="DAB":
        winners.append(leaders[0]!=leaders[1])
print("DAB subsets with a change at the top",sum(winners),"/",len(winners))
assert sum(winners)==5 and len(winners)==7
assert compare(settings["CiteVQA","Overall"]) == Counter(eligible=188, reversed=40)

for only_zero, gap in ((False,0),(True,0),(False,5)):
    total = sum((compare(v,gap,only_zero) for (s,_),v in settings.items() if s=="DAB"),Counter())
    expected = {(False,0):(296,1147),(True,0):(151,688),(False,5):(171,824)}
    assert (total["reversed"],total["eligible"])==expected[only_zero,gap]
    print("DAB pair-subset counts", "zero-shot only" if only_zero else "all", "gap >=", gap, show(total))

