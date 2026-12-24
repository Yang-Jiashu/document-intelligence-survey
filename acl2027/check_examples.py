"""Arithmetic checks for the illustrative cases only. Python 3, no dependencies."""
from fractions import Fraction as F

def margin_change(prior_profit):
    return 100 * (F(150, 1000) - F(prior_profit, 800))

assert [margin_change(x) for x in (96, 104, 112)] == [3, 2, 1]

# Both answer checks pass. Judged relevance is below 4. Every hit
# exactly matches one of five disjoint gold regions. All extras miss.
for h, e, dab, saa in [(2,0,True,False), (2,1,False,False),
                       (3,0,True,True), (3,4,False,True)]:
    f1, recall = F(2*h, 5+h+e), F(h, 5)
    assert (f1 > F(1,2)) == dab
    assert (recall >= F(3,5)) == saa
    print(h, e, f1, recall, dab, saa)
print("All constructed cases pass. No model or official scorer was run.")

# Appendix C.1 and Figure 3. Check every possible hit count and
# distractor count in [0,20] for 1--20 disjoint reference regions.
for g in range(1,21):
    for h in range(g+1):
        for e in range(21):
            dab = F(2*h, g+h+e) > F(1,2)
            saa = F(h,g) >= F(3,5)
            assert dab == (3*h > g+e) == (h >= (g+e)//3 + 1)
            assert saa == (5*h >= 3*g) == (h >= (3*g+4)//5)
# Thresholding changes the winner even when all citations pass.
scores_a, scores_b = (5,5,3), (4,4,4)
assert sum(scores_a) > sum(scores_b)
assert sum(x >= 4 for x in scores_a) < sum(x >= 4 for x in scores_b)
print("Threshold formulas and answer-score example verified.")
