import math
import pandas as pd
from vatdisc.estimate import stratified_proportion, wilson, worst_case_margin, kish_deff


def _toy(p_by_stratum, N_by_stratum, n=100):
    rows = []
    for h, p in p_by_stratum.items():
        k = round(p * n)
        rows += [dict(stratum=h, N_h=N_by_stratum[h], y=int(i < k)) for i in range(n)]
    return pd.DataFrame(rows)


def test_point_estimate_is_weighted_mean():
    N = {"A": 900, "B": 100}
    r = stratified_proportion(_toy({"A": 0.1, "B": 0.5}, N), "y")
    assert math.isclose(r.p_st, 0.9 * 0.1 + 0.1 * 0.5)


def test_variance_matches_hand_calculation():
    N = {"A": 900_000, "B": 100_000}
    r = stratified_proportion(_toy({"A": 0.1, "B": 0.5}, N), "y")
    fpcA, fpcB = 1 - 100 / 900_000, 1 - 100 / 100_000
    var = 0.81 * fpcA * 0.09 / 99 + 0.01 * fpcB * 0.25 / 99
    assert math.isclose(r.se, math.sqrt(var), rel_tol=1e-9)


def test_uncovered_bounds():
    N = {"A": 1000}
    r = stratified_proportion(_toy({"A": 0.2}, N), "y", uncovered=10)
    lo, hi = r.full_frame_bounds
    assert math.isclose(lo, 0.2 * 1000 / 1010) and math.isclose(hi, (200 + 10) / 1010)


def test_wilson_known_value():
    lo, hi = wilson(0, 100)          # no successes: interval still has positive width
    assert lo == 0 and 0.03 < hi < 0.04


def test_worst_case_margin_for_our_design():
    N = {"S1": 1_129_631, "S2": 1_591_862, "S3": 1_358_986, "S4": 131_281}
    n = {h: 100 for h in N}
    m = worst_case_margin(N, n)
    assert 0.055 < m < 0.057         # about +/-5.6 pp, NOT +/-5 pp


def test_kish_equal_weights_is_one():
    assert math.isclose(kish_deff(pd.Series([2.0] * 10)), 1.0)
