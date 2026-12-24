"""Reproduce the survey's descriptive comparisons in Python 3 (no dependencies).

scores.csv: CiteVQA v2, Table 2 (Ans., SAA) and DocAttriBench, Table 5
(Acc_txt, Acc). localization.csv: CiteVQA v2, Table 12 (Page., Rec., Prec.,
F1). All inputs are published means on the 0--100 scale. Source PDFs:
https://arxiv.org/pdf/2605.12882v2
https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf
"""
from csv import DictReader
from collections import defaultdict, Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
CV, DAB = 'CiteVQA', 'DAB'


def read_data():
    scores = defaultdict(dict)
    loc = defaultdict(dict)
    with (HERE / 'scores.csv').open(encoding='utf-8') as f:
        for r in DictReader(f):
            key = r['study'], r['condition']
            assert r['model'] not in scores[key]
            scores[key][r['model']] = D(r['answer']), D(r['joint']), r['group']
    with (HERE / 'localization.csv').open(encoding='utf-8') as f:
        for r in DictReader(f):
            subset = r['condition']
            assert r['model'] not in loc[subset]
            loc[subset][r['model']] = tuple(D(r[col]) for col in
                ('page_recall', 'box_recall', 'box_precision', 'box_f1'))
    assert len(scores) == 11 and len(loc) == 4
    for (study, subset), pool in scores.items():
        assert len(pool) == (20 if study == CV else 19)
        assert all(0 <= a <= 100 and 0 <= j <= 100 for a, j, _ in pool.values())
        if study == CV:
            assert pool.keys() == loc[subset].keys()
            assert all(0 <= x <= 100 for row in loc[subset].values() for x in row)
        else:
            assert pool.keys() == scores[DAB, 'DocVQA'].keys()
    return scores, loc


def compare(pool, i=0, j=1, min_gap=0, common=()):
    """Strict reversals, excluding ties at displayed precision in both columns."""
    c = Counter()
    for x, y in combinations(pool.values(), 2):
        a, b = x[i] - y[i], x[j] - y[j]
        if a == 0 or b == 0 or abs(a) < min_gap or any(x[k] == y[k] for k in common):
            continue
        c['eligible'] += 1
        c['reversed'] += int(a*b < 0)
    return c


def counts(c):
    return c['reversed'], c['eligible']


def show(c):
    n, d = counts(c)
    return f'{n}/{d} ({100*n/d:.1f}%)'


def selection(pools, verbose=False, pessimistic=False):
    """Select separately in each subset; give equal weight to all seven losses."""
    losses = []
    changes = 0
    for subset, pool in pools.items():
        best_answer = max(v[0] for v in pool.values())
        tied = [m for m, v in pool.items() if v[0] == best_answer]
        # Analyze both ends of a tie. The two main pools have unique winners.
        a = (min if pessimistic else max)(tied, key=lambda m: pool[m][1])
        j = max(pool, key=lambda m: pool[m][1])
        assert sum(v[1] == pool[j][1] for v in pool.values()) == 1
        if verbose:
            assert len(tied) == 1
        gap = pool[j][1] - pool[a][1]
        losses.append(gap)
        changes += int(a != j)
        if verbose:
            print(' ', subset, a, pool[a][1], 'vs', j, pool[j][1], 'loss', gap)
    return changes, round(mean(losses), 2)


def aggregate(pools, gap=0):
    return sum((compare(p, min_gap=gap) for p in pools.values()), Counter())


def main():
    scores, loc = read_data()
    print('CiteVQA | page recall vs box recall | box recall vs box F1 | common pairs')
    expected = {'Single': (26,189,2,189), 'Multi-1': (24,189,2,190),
                'Multi-N': (18,190,1,187), 'Overall': (26,190,1,189)}
    for setting, pool in loc.items():
        a, b = compare(pool, 0, 1), compare(pool, 1, 3)
        assert counts(a) + counts(b) == expected[setting]
        x, y = compare(pool, 0, 1, common=(3,)), compare(pool, 1, 3, common=(0,))
        print(setting, show(a), show(b), '|', show(x), show(y))
        assert x['eligible'] == y['eligible'] and x['reversed'] > y['reversed']
    print('Published answer vs joint | all | absolute answer gap >= 5')
    for key, pool in scores.items():
        print(*key, show(compare(pool)), show(compare(pool, min_gap=5)))
    cv = scores[CV, 'Overall']
    assert counts(compare(cv)) == (40, 188)
    assert counts(compare(cv, min_gap=5)) == (14, 137)
    full = {k: v for (s, k), v in scores.items() if s == DAB}
    zero = {k: {m: v for m, v in pool.items() if v[2] == 'zero-shot'}
            for k, pool in full.items()}
    assert len(full) == 7 and all(len(p) == 15 for p in zero.values())
    assert counts(aggregate(full, 5)) == (171, 824)
    for name, pools, expected in [('all', full, (296,1147,5,D('8.47'))),
                                  ('zero-shot', zero, (151,688,1,D('0.11')))]:
        print('DAB', name, show(aggregate(pools)), 'gap >= 5', show(aggregate(pools, 5)))
        result = selection(pools, verbose=True)
        print(' changes, mean loss:', result)
        assert counts(aggregate(pools)) + result == expected
    print('Zero-shot leave-one-out | omitted | reversals | changes | mean loss')
    for omitted in zero['DocVQA']:
        pools = {k: {m: v for m, v in pool.items() if m != omitted}
                 for k, pool in zero.items()}
        c = aggregate(pools)
        changes, loss = selection(pools)
        worst = selection(pools, pessimistic=True)
        print(omitted, show(c), changes, loss, 'to', worst[1])
        if omitted != 'InternVL3.5-38B':
            assert worst == (changes, loss)
        if omitted == 'Qwen3-VL-32B':
            assert counts(c) == (148, 590) and (changes, loss) == (6, D('4.97'))
        elif omitted == 'InternVL3.5-38B':
            assert changes == 1 and loss == D('0.24') and worst == (1, D('0.49'))
        else:
            assert changes == 1 and loss == D('0.11')


if __name__ == '__main__':
    main()
