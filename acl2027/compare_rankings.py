"""Reproduce the survey's descriptive comparisons in Python 3 (no dependencies).

scores.csv: CiteVQA v2, Table 2 (Ans., SAA) and DocAttriBench, Table 5
(Acc_txt, Acc). localization.csv: CiteVQA v2, Table 12 (Page., Rec., Prec.,
F1). All inputs are published means on the 0--100 scale. Source PDFs:
https://arxiv.org/pdf/2605.12882v2
https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf

DAB subset means have equal weight. All comparisons use printed decimals.
Tolerance intervals describe the range over eligible choices, without
assigning probabilities to those choices or estimating sampling uncertainty.
"""
from csv import DictReader
from collections import defaultdict, Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean, median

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
            assert study == DAB
            reference = scores[DAB, 'DocVQA']
            assert pool.keys() == reference.keys()
            assert all(row[2] == reference[m][2] for m, row in pool.items())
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


def answer_candidates(pool, epsilon=0):
    """Include the leader and all models within epsilon answer points, inclusive."""
    assert epsilon >= 0
    best = max(row[0] for row in pool.values())
    return [m for m, row in pool.items() if best - row[0] <= epsilon]


def joint_leaders(pool):
    best = max(row[1] for row in pool.values())
    return best, [m for m, row in pool.items() if row[1] == best]


def selection(pools, verbose=False, pessimistic=False, epsilon=0):
    """Choose the best or worst eligible joint score separately in each subset."""
    losses = []
    changes = 0
    for subset, pool in pools.items():
        candidates = answer_candidates(pool, epsilon)
        a = (min if pessimistic else max)(candidates, key=lambda m: pool[m][1])
        best_joint, leaders = joint_leaders(pool)
        gap = best_joint - pool[a][1]
        losses.append(gap)
        # Any joint co-winner counts as agreement, regardless of CSV row order.
        changes += int(gap > 0)
        if verbose:
            print(' ', subset, a, pool[a][1], 'vs', '/'.join(leaders), best_joint, 'loss', gap)
    return changes, round(mean(losses), 2)


def aggregate(pools, gap=0):
    return sum((compare(p, min_gap=gap) for p in pools.values()), Counter())


def common_localization(loc):
    """Compare three contrasts on exactly the same pairs within each setting."""
    expected = {'Single': (187, 26, 4, 1), 'Multi-1': (188, 24, 2, 2),
                'Multi-N': (187, 17, 2, 1), 'Overall': (188, 26, 2, 1)}
    print('CiteVQA untied on all four | page R vs box R | box R vs box P | box R vs box F1')
    for setting, pool in loc.items():
        results = [compare(pool, i, j, common=range(4))
                   for i, j in [(0, 1), (1, 2), (1, 3)]]
        n, *reversals = expected[setting]
        assert all(c['eligible'] == n for c in results)
        assert [c['reversed'] for c in results] == reversals
        print(setting, *map(show, results), sep=' | ')


def citevqa_selection(scores):
    """Report Overall independently of its three component scenarios."""
    print('CiteVQA | answer pick | Ans | SAA | joint pick | Ans | SAA | SAA loss')
    expected = {'Single': '14.3', 'Multi-1': '22.8', 'Multi-N': '16.5', 'Overall': '17.0'}
    for scenario, loss in expected.items():
        pool = scores[CV, scenario]
        a, = answer_candidates(pool)
        best, (j,) = joint_leaders(pool)
        gap = best - pool[a][1]
        assert (a, j) == ('GPT-5.4', 'Gemini-3.1-Pro-Preview')
        assert gap == D(loss)
        print(scenario, a, *pool[a][:2], j, *pool[j][:2], gap, sep=' | ')


def fixed_size_pools(full, zero):
    """Keep the same 15 candidates across all seven DAB subsets in each pool."""
    baseline = frozenset(zero['DocVQA'])
    totals = {}
    ties = Counter()
    for models in combinations(full['DocVQA'], 15):
        low = high = 0
        for subset, rows in full.items():
            pool = {m: rows[m] for m in models}
            candidates = answer_candidates(pool)
            if len(candidates) > 1:
                ties[subset] += 1
            scores = [pool[m][1] for m in candidates]
            best, _ = joint_leaders(pool)
            low += best - max(scores)
            high += best - min(scores)
        totals[frozenset(models)] = low, high

    assert len(totals) == 3876 and ties == {'VisualWebB': 14}
    assert sum(lo < hi for lo, hi in totals.values()) == 14
    print('DAB pools of 15', len(totals), '| answer ties by subset', dict(ties))
    print('Tie rule | minimum | second | median | maximum | unique minimizing pool')
    for i, rule in enumerate(('best joint', 'worst joint')):
        # Work with exact sums up to the final division, including for the median.
        values = sorted(t[i] for t in totals.values())
        assert totals[baseline][i] == values[0] < values[1]
        stats = [round(x / len(full), 2) for x in
                 (values[0], values[1], median(values), values[-1])]
        assert stats == list(map(D, ('0.11', '3.04', '8.47', '19.47')))
        print(rule, *stats, 'zero-shot', sep=' | ')


def evidence_failure_bounds(full):
    """Lower bounds assuming common questions and weights for DAB A and J."""
    # For B = 100 * P(answer > 0.5), 2A - 100 <= B. Rounding A and J
    # to one decimal can inflate 2A - 100 - J by up to 3 * 0.05 points.
    bounds = {(s, m): max(0, 2*a - 100 - j - D('0.15'))
              for s, pool in full.items() for m, (a, j, _) in pool.items()}
    positive = sum(x > 0 for x in bounds.values())
    example = bounds['SlideVQA', 'Qwen3-VL-32B']
    assert (positive, len(bounds), example) == (48, 133, D('23.85'))
    print(f'DAB positive lower bounds | {positive}/{len(bounds)} model-subset cells')
    print('SlideVQA | Qwen3-VL-32B | answer pass, box fail | lower bound (%)', example)
    summaries = {
        'DocVQA': (10, '31.25'), 'VisualMRC': (9, '33.15'), 'VISA': (3, '12.05'),
        'SlideVQA': (10, '38.65'), 'VisualWebB': (12, '28.05'),
        'LongDocURL': (0, '0.00'), 'MMLongB-Doc': (4, '15.35'),
    }
    print('DAB | positive bounds | maximum lower bound (%)')
    for s, (count, largest) in summaries.items():
        row = [bounds[s, m] for m in full[s]]
        result = sum(x > 0 for x in row), max(row)
        assert result == (count, D(largest))
        print(s, *result, sep=' | ')


def tolerance_analysis(name, pools):
    """Average the seven per-subset extrema, rounding only the final means."""
    expected = {
        'all': [('8.47', '8.47'), ('8.47', '11.64'), ('8.47', '11.77'),
                ('8.47', '11.77'), ('7.94', '11.77'), ('5.66', '21.74')],
        'zero-shot': [('0.11', '0.11'), ('0.11', '7.46'), ('0.11', '7.46'),
                      ('0.11', '7.46'), ('0.00', '7.83'), ('0.00', '20.50')],
    }
    print('DAB pool | epsilon | best mean loss | worst mean loss')
    bounds = []
    for eps in map(D, ('0', '0.1', '0.5', '1', '2', '5')):
        best = selection(pools, epsilon=eps)[1]
        worst = selection(pools, epsilon=eps, pessimistic=True)[1]
        assert 0 <= best <= worst
        if bounds:
            assert best <= bounds[-1][0] and worst >= bounds[-1][1]
        bounds.append((best, worst))
        print(name, eps, best, worst, sep=' | ')
    assert bounds == [(D(lo), D(hi)) for lo, hi in expected[name]]

    print('  Subsets with multiple candidates at epsilon 0.1 | model (answer, joint, loss)')
    near = set()
    for subset, pool in pools.items():
        candidates = answer_candidates(pool, D('0.1'))
        if len(candidates) == 1:
            continue
        near.add(subset)
        best_joint, _ = joint_leaders(pool)
        print(' ', subset)
        for m in sorted(candidates, key=lambda m: pool[m][0], reverse=True):
            a, j, _ = pool[m]
            print(f'    {m} ({a}, {j}, {best_joint - j})')
    assert near == ({'VisualMRC', 'VISA', 'LongDocURL'} if name == 'all'
                    else {'VisualMRC', 'VISA'})


def specialist_analysis(full, zero):
    """Recompute both leaders and all pair counts after each pool change."""
    baseline = set(zero['DocVQA'])
    all_models = set(full['DocVQA'])
    specialists = {
        'VISA-7B': (194, 791, 3, D('3.04')),
        'MAPPET-7B': (174, 792, 4, D('5.84')),
        'MAPPET-8B': (179, 793, 4, D('7.90')),
        'MAPPET-I-8B': (187, 793, 5, D('5.50')),
    }
    assert all_models - baseline == specialists.keys()
    cases = [('zero-shot', baseline, (151, 688, 1, D('0.11')))]
    cases.extend(('zero-shot + ' + m, baseline | {m}, expected)
                 for m, expected in specialists.items())
    cases.extend([('all - MAPPET-8B', all_models - {'MAPPET-8B'}, (258, 1021, 5, D('6.63'))),
                  ('all', all_models, (296, 1147, 5, D('8.47')))])
    print('DAB pool | models | reversals | changes | mean loss')
    for label, models, expected in cases:
        pools = {k: {m: row for m, row in p.items() if m in models}
                 for k, p in full.items()}
        assert all(len(answer_candidates(p)) == 1 for p in pools.values())
        c = aggregate(pools)
        changes, loss = selection(pools)
        assert counts(c) + (changes, loss) == expected
        print(label, len(models), show(c), changes, loss, sep=' | ')
        for subset, pool in pools.items():
            best, leaders = joint_leaders(pool)
            if len(leaders) > 1:
                print(' ', subset, 'joint co-winners', *leaders, 'at', best,
                      '| answer winner', *answer_candidates(pool))


def macro_winners(pools):
    """Maximize unrounded equal-weight means, equivalently their exact sums."""
    models = next(iter(pools.values())).keys()
    assert all(p.keys() == models for p in pools.values())
    winners = []
    for col in (0, 1):
        totals = {m: sum(p[m][col] for p in pools.values()) for m in models}
        best = max(totals.values())
        tied = [m for m, total in totals.items() if total == best]
        assert len(tied) == 1, tied
        winners.append(tied[0])
    return tuple(winners)


def fixed_model_analysis(name, pools):
    """Compare a single model per criterion, then select on six and test on one."""
    a, j = macro_winners(pools)
    assert a == 'Qwen3-VL-32B' and j == ('MAPPET-8B' if name == 'all' else a)
    print('DAB', name, 'criterion | fixed model | mean answer | mean joint')
    for criterion, m in [('answer', a), ('joint', j)]:
        scores = [mean(p[m][col] for p in pools.values()) for col in (0, 1)]
        print(criterion, m, *(round(x, 2) for x in scores), sep=' | ')
    delta = mean(p[j][1] - p[a][1] for p in pools.values())
    print(f'  Mean joint difference (joint pick minus answer pick) {delta:+.2f}')
    print('Held out | answer pick on six | joint pick on six | test joint scores | difference')
    differences = {}
    for subset, test in pools.items():
        train = {k: p for k, p in pools.items() if k != subset}
        assert len(train) == 6
        x, y = macro_winners(train)
        assert (x, y) == (a, j)
        d = test[y][1] - test[x][1]  # Signed: the joint pick can lose on the seventh.
        differences[subset] = d
        print(subset, x, y, f'{test[x][1]} vs {test[y][1]}', f'{d:+.1f}', sep=' | ')
    held_out = mean(differences.values())
    print(f'  Mean signed held-out difference {held_out:+.2f}')
    assert held_out == delta
    assert round(held_out, 2) == (D('11.09') if name == 'all' else 0)
    assert differences['MMLongB-Doc'] == (D('-1.4') if name == 'all' else 0)


def leader_crosstab(localization, responses):
    """Track the same Overall pairs across CiteVQA Tables 12 and 2."""
    assert localization.keys() == responses.keys()
    cells = Counter()
    for x, y in combinations(localization, 2):
        diff = [a - b for a, b in zip(localization[x], localization[y])]
        # Use the same four-way tie exclusion as Table 3a.
        if 0 in diff or diff[0] * diff[1] >= 0:
            continue
        page, box = (x, y) if diff[0] > 0 else (y, x)

        def winner(column):
            delta = responses[page][column] - responses[box][column]
            return 'Page' if delta > 0 else 'Box' if delta < 0 else 'Tie'

        cells[winner(0), winner(1)] += 1
    return cells


def stability_checks(localization, responses, full):
    """Descriptive checks on published means. Pairs share models."""
    paired = []
    switches = []
    for x, y in combinations(localization, 2):
        delta = [a-b for a, b in zip(localization[x], localization[y])]
        if 0 in delta:
            continue
        page, box = (x, y) if delta[0] > 0 else (y, x)
        flip = delta[0] * delta[1] < 0
        paired.append((page, box, min(abs(delta[0]), abs(delta[1])), flip))
        if (flip and responses[page][0] > responses[box][0]
                and responses[page][1] < responses[box][1]):
            switches.append((page, box))
    def ratio(rows):
        return sum(row[3] for row in rows), len(rows)
    margins = [ratio([r for r in paired if r[2] >= k]) for k in range(6)]
    assert margins == [(26,188), (17,176), (12,161), (7,144), (3,128), (2,118)]
    print("CiteVQA Overall | minimum gap in both recall columns | reversals/eligible")
    for k, (n, d) in enumerate(margins):
        print(k, f"{n}/{d}", f"{100*n/d:.1f}%", sep=" | ")
    omitted = {m: ratio([r for r in paired if m not in r[:2]]) for m in localization}
    values = sorted(omitted.values(), key=lambda p: p[0] / p[1])
    low, high = values[0], values[-1]
    assert (low, high) == ((21,169), (26,169))
    print("Deletion range", low, high, "Page-to-box switches", switches)
    assert set(switches) == {('Qwen3.6-Plus', 'Gemma-4-31B'),
                             ('Qwen3.5-397B-A17B', 'Kimi-K2.5'),
                             ('Qwen3.5-27B', 'Kimi-K2.5'),
                             ('Qwen3-VL-32B', 'Gemma-4-31B')}
    participants = Counter(m for x, y, d, flip in paired if flip for m in (x,y))
    assert len(participants) == 19 and max(participants.values()) == 5
    print("Participation in 26 pairs", participants)

    # X is the individual answer score on [0,1]. For t >= 50,
    # P(X > t/100, Y > .5) <= J/100. The original J stays fixed.
    # Compare integer numerators so a rounding boundary stays exactly zero.
    def numerator(a, j, t):
        return 100*(a-D('0.05')-t) - (100-t)*(j+D('0.05'))
    cells = [sum(numerator(a,j,t)>0 for pool in full.values() for a,j,_ in pool.values())
             for t in range(50,71,5)]
    assert cells == [48,41,30,11,0]
    print("DAB positive bounds for answer cutoffs 50:5:70", cells)
    totals = [sum(pool[m][1] for pool in full.values())
              for m in ('Qwen3-VL-32B','MAPPET-8B')]
    assert totals == [D('181.5'),D('259.1')]
    print("Seven joint-score sums", totals, "gap", round((totals[1]-totals[0])/7,2))


def scenario_check(scores, loc):
    """Treat published question counts as illustrative weights, not model denominators."""
    scenarios = {'Single': 987, 'Multi-1': 487, 'Multi-N': 423}
    n = sum(scenarios.values())
    assert n == 1897
    models = scores[CV, 'Overall']
    def weighted(table, m, k):
        return sum(table[s][m][k] * w for s, w in scenarios.items()) / n
    def aggregate_at_printed_precision(table, columns):
        return {m: tuple(round(weighted(table, m, k), 1) for k in range(columns))
                for m in models}
    by_scenario = {s: scores[CV, s] for s in scenarios}
    scenario_scores = aggregate_at_printed_precision(by_scenario, 2)
    scenario_loc = aggregate_at_printed_precision(loc, 4)
    seed = weighted(by_scenario, 'Seed2.0-Pro', 1)
    print('Seed2.0-Pro: question-weighted SAA', round(seed, 2),
          'published', models['Seed2.0-Pro'][1])
    assert round(seed, 2) == D('43.68') and models['Seed2.0-Pro'][1] == D('44.1')
    for label, score, boxes in [('Published', models, loc['Overall']),
                                ('Question-weighted', scenario_scores, scenario_loc)]:
        rc = counts(compare(boxes, 0, 1, common=(2, 3)))
        joint = counts(compare(score))
        leaders = [sorted(m for m in models if score[m][i] ==
                          max(row[i] for row in score.values())) for i in (0, 1)]
        print(label, 'page vs box', rc, 'answer vs joint', joint, 'leaders', leaders)
        assert rc == (26, 188) and joint == (40, 188)
        assert leaders == [['GPT-5.4'], ['Gemini-3.1-Pro-Preview']]
    test_qa = {'DocVQA': 467, 'VisualMRC': 4857, 'VISA': 2779, 'SlideVQA': 1235,
               'VisualWebB': 233, 'LongDocURL': 688, 'MMLongB-Doc': 276}
    assert set(test_qa) == {s for tag, s in scores if tag == DAB}
    assert sum(test_qa.values()) == 10535


def main():
    scores, loc = read_data()
    scenario_check(scores, loc)
    print('CiteVQA | page recall vs box recall | box recall vs box F1 | common pairs')
    expected = {'Single': (26,189,2,189), 'Multi-1': (24,189,2,190),
                'Multi-N': (18,190,1,187), 'Overall': (26,190,1,189)}
    for setting, pool in loc.items():
        a, b = compare(pool, 0, 1), compare(pool, 1, 3)
        assert counts(a) + counts(b) == expected[setting]
        x, y = compare(pool, 0, 1, common=(3,)), compare(pool, 1, 3, common=(0,))
        print(setting, show(a), show(b), '|', show(x), show(y))
        assert x['eligible'] == y['eligible'] and x['reversed'] > y['reversed']
    overall = loc['Overall']
    pairwise = compare(overall, 1, 2)
    assert counts(pairwise) == (2, 188)
    print('Overall, box recall vs precision with pairwise tie removal', show(pairwise))
    common_localization(loc)
    print('Published answer vs joint | all | absolute answer gap >= 5')
    for key, pool in scores.items():
        print(*key, show(compare(pool)), show(compare(pool, min_gap=5)))
    cv = scores[CV, 'Overall']
    matched = leader_crosstab(overall, cv)
    assert sum(matched.values()) == 26
    assert matched == Counter({('Page', 'Page'): 11, ('Page', 'Box'): 4,
                               ('Box', 'Box'): 10, ('Tie', 'Box'): 1})
    print('CiteVQA Overall | Page vs box reversals | SAA leader')
    print('Answer leader | Page | Box | Tie | Total')
    for row in ('Page', 'Box', 'Tie'):
        values = [matched[row, col] for col in ('Page', 'Box', 'Tie')]
        print(row, *values, sum(values), sep=' | ')
    assert counts(compare(cv)) == (40, 188)
    assert counts(compare(cv, min_gap=5)) == (14, 137)
    citevqa_selection(scores)
    full = {k: v for (s, k), v in scores.items() if s == DAB}
    zero = {k: {m: v for m, v in pool.items() if v[2] == 'zero-shot'}
            for k, pool in full.items()}
    assert len(full) == 7 and all(len(p) == 15 for p in zero.values())
    assert counts(aggregate(full, 5)) == (171, 824)
    assert counts(aggregate(zero, 5)) == (97, 492)
    for name, pools, expected in [('all', full, (296,1147,5,D('8.47'))),
                                  ('zero-shot', zero, (151,688,1,D('0.11')))]:
        print('DAB', name, show(aggregate(pools)), 'gap >= 5', show(aggregate(pools, 5)))
        result = selection(pools, verbose=True)
        print(' changes, mean loss:', result)
        assert counts(aggregate(pools)) + result == expected
        tolerance_analysis(name, pools)
        fixed_model_analysis(name, pools)
    specialist_analysis(full, zero)
    stability_checks(overall, cv, full)
    fixed_size_pools(full, zero)
    evidence_failure_bounds(full)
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
