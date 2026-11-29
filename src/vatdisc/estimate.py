"""Stratified estimation of a proportion (e.g. share of companies with a verified VAT number).

Notation (Cochran, *Sampling Techniques*, ch. 5):
    N_h  frame size of stratum h          n_h  sample size in stratum h
    W_h  = N_h / N_c (stratum share of the COVERED frame)
    p_h  sample proportion in stratum h

    p_st      = sum_h W_h * p_h
    Var(p_st) = sum_h W_h^2 * (1 - n_h/N_h) * p_h (1 - p_h) / (n_h - 1)

(1 - n_h/N_h) is the finite population correction. Here it is ~1 because n_h / N_h < 0.001.
Normal-approximation 95% interval: p_st +/- 1.96 * sqrt(Var). Per-stratum intervals use
Wilson, which behaves better than the normal approximation when p_h is near 0 or 1.

Coverage of the frame: the 'OTHER' stratum (779 companies) had zero chance of
selection. Estimates therefore refer to the COVERED frame (N_c). For the full frame
(N = N_c + N_other) bounds are reported that assume the uncovered companies are all 0 or all 1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import pandas as pd

Z95 = 1.959964


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


@dataclass
class StratifiedResult:
    p_st: float
    se: float
    ci_low: float
    ci_high: float
    n: int
    covered_frame: int
    uncovered: int
    full_frame_bounds: tuple[float, float]
    design_effect: float
    effective_n: float
    per_stratum: pd.DataFrame


def stratified_proportion(df: pd.DataFrame, outcome: str, stratum: str = "stratum",
                          N_col: str = "N_h", uncovered: int = 0) -> StratifiedResult:
    """df: one row per sampled unit with a 0/1 `outcome` and its stratum's N_h."""
    g = df.groupby(stratum).agg(n_h=(outcome, "size"), k_h=(outcome, "sum"),
                                N_h=(N_col, "first"))
    g["p_h"] = g.k_h / g.n_h
    Nc = g.N_h.sum()
    g["W_h"] = g.N_h / Nc
    g["fpc"] = 1 - g.n_h / g.N_h
    g["var_term"] = g.W_h ** 2 * g.fpc * g.p_h * (1 - g.p_h) / (g.n_h - 1)
    g[["wilson_low", "wilson_high"]] = [wilson(int(k), int(n)) for k, n in zip(g.k_h, g.n_h)]

    p_st = float((g.W_h * g.p_h).sum())
    se = math.sqrt(float(g.var_term.sum()))
    n = int(g.n_h.sum())
    # Design effect vs a simple random sample of the same n, at the observed p_st.
    var_srs = p_st * (1 - p_st) / (n - 1) if 0 < p_st < 1 else float("nan")
    deff = (se ** 2) / var_srs if var_srs and var_srs > 0 else float("nan")
    N = Nc + uncovered
    bounds = (p_st * Nc / N, (p_st * Nc + uncovered) / N)
    return StratifiedResult(p_st, se, max(0.0, p_st - Z95 * se), min(1.0, p_st + Z95 * se),
                            n, int(Nc), uncovered, bounds, deff,
                            n / deff if deff == deff and deff > 0 else float("nan"),
                            g.round(6))


def worst_case_margin(N_h: dict[str, int], n_h: dict[str, int]) -> float:
    """95% half-width of p_st when every p_h = 0.5 (the largest possible variance)."""
    Nc = sum(N_h.values())
    var = sum((N_h[h] / Nc) ** 2 * (1 - n_h[h] / N_h[h]) * 0.25 / (n_h[h] - 1) for h in N_h)
    return Z95 * math.sqrt(var)


def kish_deff(weights: pd.Series) -> float:
    """Kish's design effect due to unequal weights: n * sum(w^2) / (sum w)^2."""
    w = weights.astype(float)
    return len(w) * float((w ** 2).sum()) / float(w.sum()) ** 2
