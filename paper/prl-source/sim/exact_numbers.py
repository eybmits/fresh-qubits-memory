"""Exact (non-sampled) numbers for the supplemental figures. Writes exact_numbers.json.
They belong to the error-correcting reservoir, the washout, and the cooling reservoir of Supplemental Secs. IV, VIII, and IX."""
import json
from fractions import Fraction
from math import comb, log, ceil, floor, sqrt
import numpy as np
from scipy.stats import binom

out = {}

# ---------------------------------------------------------------- error-correcting reservoir (repetition code)
def p_r(r, q):
    p = Fraction(1, 1) * (1 - Fraction(q).limit_denominator(10 ** 6)) / 2
    return sum(Fraction(comb(r, j)) * p ** j * (1 - p) ** (r - j) for j in range(r // 2 + 1, r + 1))
def half_life(r, q):
    lam = 1 - 2 * float(p_r(r, q))
    return floor(log(2) / -log(lam)) if lam < 1 else float("inf")
def depth_rep(r, q, eps):
    lam = 1 - 2 * float(p_r(r, q))
    return log(q / eps) / -log(lam)
out["rep_halflife_table"] = {}
for q in (0.8, 0.9, 0.95, 0.99):
    out["rep_halflife_table"][str(q)] = {str(k): half_life(k - 2, q) for k in (3, 5, 9, 13, 17)}
out["rep_depth_q09"] = {str(k): depth_rep(k - 2, 0.9, 1e-2) for k in range(3, 20, 2)}

# ---------------------------------------------------------------- washout of an initial state (U = I)
def tv_copies(m, L, q):
    a = (1 + q ** L) / 2                         # probability that a copy still reads its initial value
    j = np.arange(m + 1)
    return 0.5 * np.abs(binom.pmf(j, m, a) - binom.pmf(j, m, 1 - a)).sum()
q = 0.9
Ls = list(range(0, 121))
out["washout"] = {}
for m in (1, 10, 100, 1000, 10000):
    out["washout"][str(m)] = [float(tv_copies(m, L, q)) for L in Ls]
ms = np.unique(np.round(np.logspace(0, 4.5, 40)).astype(int))
tw = []
for m in ms:
    L = 0
    while tv_copies(int(m), L, q) > 1e-2:
        L += 1
    tw.append(L)
out["washout_time"] = dict(m=[int(x) for x in ms], t=tw,
    upper=[ceil(log(sqrt(m) / 1e-2) / -log(q)) for m in ms],
    lower=[(log(m) - log(4 / (1e-2 * 2))) / (-2 * log(q)) for m in ms])  # placeholder, recomputed below
# Chebyshev lower bound: trace distance >= 2(1 - 2/(m q^{2L})) in total variation units -> TV >= 1 - 2/(m q^{2L})
# TV > eps as long as 2/(m q^{2L}) < 1 - eps  <=>  L < ln(m (1-eps)/2) / (2 ln(1/q))
out["washout_time"]["lower"] = [max(0.0, log(m * (1 - 1e-2) / 2) / (-2 * log(q))) for m in ms]

# ---------------------------------------------------------------- cooling reservoir (amplitude damping), k = 2
def cooling_error(n, q, g):
    a = (1 - q) / 2; d = q * (1 - g); ps = a / (1 - d); th = a + d / 2
    best = (1.0, None, None)
    for s in range(1, 60):
        us = ps + d ** s * (1 - ps)
        if us >= 0.5:
            continue
        r = (n - 2) // (s + 1)
        if r < 1:
            break
        thr = ceil(th * r - 1e-12)                       # decide 1 iff count >= th*r
        e0 = binom.sf(thr - 1, r, a + d * us)            # P[Bin >= thr]
        e1 = binom.cdf(thr - 1, r, a + d * (1 - us))     # P[Bin < thr]
        e = max(e0, e1)
        if e < best[0]:
            best = (float(e), s, r)
    return best
out["cooling"] = {}
for g in (0.1, 0.3, 0.5):
    ns = list(range(10, 1601, 10))
    res = [cooling_error(n, 0.9, g) for n in ns]
    out["cooling"][str(g)] = dict(n=ns, err=[x[0] for x in res], s=[x[1] for x in res], r=[x[2] for x in res])
# smallest n with error <= 1e-6 at gamma = 0.3
for g in (0.1, 0.3, 0.5):
    n = 4
    while cooling_error(n, 0.9, g)[0] > 1e-6:
        n += 1
    out.setdefault("cooling_n_1e6", {})[str(g)] = (n, cooling_error(n, 0.9, g))
out["rep_p15"] = float(p_r(15, 0.9))

json.dump(out, open("exact_numbers.json", "w"))
print("half-lives:", out["rep_halflife_table"])
print("rep depth q=0.9 eps=0.01:", {k: round(v, 1) for k, v in out["rep_depth_q09"].items()})
print("washout times:", list(zip(out["washout_time"]["m"], out["washout_time"]["t"]))[::6])
print("cooling n for 1e-6:", out["cooling_n_1e6"])
print("p_15 =", out["rep_p15"])
