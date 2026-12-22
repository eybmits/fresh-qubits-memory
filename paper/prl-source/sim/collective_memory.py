#!/usr/bin/env python3
"""The collective memory of Theorems S7 and S12: rates, exact finite-register bounds, and their validation.

Writes collective_memory.json (read by figures/fig2.py and figures/figS.py) and prints every number the Letter
and the Supplemental Material quote about the collective memory.

    python3 collective_memory.py            full computation (a few minutes), writes collective_memory.json
    python3 collective_memory.py --check    recomputes the quoted numbers and the validation rows with N <= 13,
                                            compares them with collective_memory.json, and asserts the
                                            statements of the text (used by scripts/reproduce_paper.py)

Construction (Supplemental Material, "The collective memory").  The register holds N bits, N odd, h = (N-1)/2;
the stored bit is the majority.  Every time step brings k = k' + 3 fresh qubits: two control qubits and a flip
ancilla (they store new bits) and k' compression ancillas.  The distance d(x) <= h of a string x is the number of
its bits that differ from its majority (its distance from the nearer pole).  On each side of the middle, the
2^(N-1) strings are ranked by distance; the strings at distance d occupy the ranks R(d) <= j < R(d+1), with
R(d) = sum_{i<d} C(N, i).  A blank step maps the string of rank j to the string of rank floor(j / 2^k') on the
same side and writes j mod 2^k' into the fresh ancillas, which are discarded at the next step and so carry the
noise entropy out.  Depolarizing noise D_q then flips every register bit independently with p = (1-q)/2.  The
stored bit is lost only when a noise step carries the register across the middle: a crossing.

Worst-case weight chain (rigorous bound for every N).  Compression maps every string at distance d to distance at
most c(d), the distance of the string of rank floor((R(d+1)-1)/2^k').  After compression to distance c, the
number of bits that disagree with the pre-noise majority is nu_c = Bin(c, 1-p) + Bin(N-c, p) (independent); a
crossing occurs iff nu_c > h, and the chain continues from min(nu_c, N - nu_c).  Started in its top state d = h,
the chain is stochastically nonincreasing, so its crossing probability per step decreases monotonically to the
stationary value p_N (every iterate is itself an upper bound).  p_N bounds the crossing probability at every step
of the true register, for every input history, and the register remembers W(eps) >= ceil((1-eps)/(2 p_N)) - 1
steps.  All crossing probabilities are sums of positive terms (direct convolution, no FFT), so values as small as
1e-31 carry no cancellation error.

Validation (true dynamics).  full_register_rate evolves the probability vector of all 2^N register strings:
ranks within a side ordered by distance, ties broken by the string read as a binary number (lexicographic order,
the convention of all stored data); noise applied as N single-bit passes; crossings counted directly
as the probability that crosses the middle during the noise step.  The two sides are not mirror images under this
tie-break, so the long-run crossing rate is the stationary flux 2 p0 p1 / (p0 + p1) between the sides; it is
computed by power iteration with a two-block aggregation step (exact at its fixed point), which converges on the
fast within-side time scale instead of the slow time scale of crossings.

Units: rates in bits per fresh qubit; W in time steps; eps = 0.01 unless stated.  Numeric precision: NumPy
float64 for the chains (binomial laws from scipy.stats.binom), mpmath with 50 digits for Theorem S7.
The theorem numbers refer to the manuscript of 22 December 2026.  The "ceiling" computed here is the one-step upper bound
of the version of 12 December 2026; it is valid but weaker than Theorem S4, which exact_rate.py evaluates.
No randomness is used.
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy
from scipy.special import ndtri
from scipy.stats import binom
import mpmath as mpm

HERE = Path(__file__).resolve().parent
OUT = HERE / "collective_memory.json"
EPS = 0.01


# ============================================================================== rates (bits per fresh qubit)
def copies_rate(q):
    """Error-correcting reservoir (repaired copies), Supplemental Sec. IV: alpha_q / ln 2 = (1/2) log2 1/(1-q^2)."""
    return 0.5 * math.log2(1.0 / (1.0 - q * q))


def lam(x, tol=1e-18):
    """Lambda(x) = sum_{m>=1} x^m / (1 - x^m), 0 <= x < 1 (the lower rate is Lambda(q^2))."""
    total, m = 0.0, 1
    while True:
        term = x ** m / (1.0 - x ** m)
        total += term
        if term < tol * max(total, 1e-300):
            return total
        m += 1


def lower_rate(q):
    """Collective memory, Theorem S7: Lambda(q^2) bits per fresh qubit, asymptotically."""
    return lam(q * q)


def upper_rate(q):
    """Leading rate of the one-step ceiling: q^2 / (1-q^2)^2 bits per fresh qubit."""
    return q * q / (1.0 - q * q) ** 2


# ============================================================================== the one-step ceiling (12 December 2026)
def log2_inv_delta(k, q):
    """Optimized one-step ceiling: log2 1/delta = (1 + sqrt B)^2 / (1 - q^2)."""
    x = q * q
    s = 1.0 - x
    if k * x >= 2 * s:
        B = x * (k / s + 2 + 2 * q * math.sqrt(2 * k / s))
    else:
        B = x * (4 + k * (1 + x) / s)
    return (1 + math.sqrt(B)) ** 2 / s


def log2_inv_delta_general(k, q, s, eta):
    """The ceiling before optimizing over the Schatten index s in (1, 2] and 0 < eta < 1 - q^2.
    s = 2, eta = 1 - q gives the bound of the first version, (1+4q)/(1-q) + beta_q k."""
    x = q * q
    return 1.0 / eta + x / (1 - x - eta) * (2 * s / (s - 1) + k * (1 + x * (s - 1)) / (1 - x))


def upper_bound_log10W(k, q, eps=EPS):
    """log10 of ceil(delta^-1 ln(1/eps)), the largest memory depth the one-step ceiling allows."""
    L = log2_inv_delta(k, q)
    if L < 50:
        return math.log10(math.ceil(2.0 ** L * math.log(1 / eps)))
    return L * math.log10(2) + math.log10(math.log(1 / eps))


# ============================================================================== Theorem S7: the collective memory
def theorem_bound(k, q, eps=EPS, dps=50):
    """Theorem S7: W_{q,k}(eps) >= ceil((1-eps) exp(kappa Lambda(q^2))) - 1 for k >= 4, kappa = y_k^2/2 (x_k in this file),
    with x_k solving PhiBar(x_k) = 2^-(k-2) (standard Gaussian tail).  Returns a dict with the exact integer W."""
    with mpm.workdps(dps):
        t = mpm.mpf(2) ** (-(k - 2))
        x0 = -float(ndtri(float(t)))
        xk = mpm.findroot(lambda z: mpm.ncdf(-z) - t, x0)
        kappa = xk ** 2 / 2
        x = mpm.mpf(q) ** 2
        L, m = mpm.mpf(0), 1
        while True:
            term = x ** m / (1 - x ** m)
            L += term
            if term < mpm.mpf(10) ** (-dps + 5):
                break
            m += 1
        X = (1 - mpm.mpf(eps)) * mpm.exp(kappa * L)
        W = int(mpm.ceil(X)) - 1
        return dict(k=k, q=q, x_k=float(xk), kappa=float(kappa), kappa_bits=float(kappa / mpm.log(2)),
                    W=W, log10W=float(mpm.log10(W)) if W > 0 else None, log2W=float(mpm.log(W, 2)) if W > 0 else None)


def theorem_curve(q, kmin=4.0, kmax=16.0, step=0.05, eps=EPS):
    """The bound of Theorem S7 for real k (for plotting): log10[(1-eps) exp(kappa Lambda)]."""
    L = lower_rate(q)
    ks = np.arange(kmin, kmax + 1e-9, step)
    xs = -ndtri(2.0 ** (-(ks - 2)))
    return ks, np.log10(1 - eps) + xs ** 2 / 2 * L / math.log(10)


# ============================================================================== error-correcting reservoir, that is, repaired copies (Supplemental Sec. IV)
def copies_pr(r, q):
    """Per-step error of a majority of r copies: Pr[Bin(r, p) > r/2], p = (1-q)/2."""
    p = (1 - q) / 2
    return sum(math.comb(r, j) * p ** j * (1 - p) ** (r - j) for j in range(r // 2 + 1, r + 1))


def copies_depth(r, q, eps=EPS):
    """Memory depth of repaired copies read out on one qubit (as in Fig. 3b): ln(q/eps) / -ln(1 - 2 p_r)."""
    return math.log(q / eps) / -math.log1p(-2 * copies_pr(r, q))


def copies_r(k):
    """Copies used with k input qubits in the comparison: the largest odd r <= k - 2."""
    r = k - 2
    return r if r % 2 == 1 else r - 1


# ============================================================================== worst-case weight chain
def rank_offsets(N):
    """R[d] = sum_{i<d} C(N, i) for d = 0, ..., h+1 (exact integers); R[h+1] = 2^(N-1)."""
    h = (N - 1) // 2
    R = [0]
    for i in range(h + 1):
        R.append(R[-1] + math.comb(N, i))
    return R


def worst_image(N, kp):
    """c(d), d = 0..h: distance of the string of rank floor((R(d+1) - 1) / 2^k'), the farthest image of distance d."""
    h = (N - 1) // 2
    R = rank_offsets(N)

    def dist_of_rank(r):            # largest d with R[d] <= r (distance is nondecreasing in rank)
        lo, hi = 0, h
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if R[mid] <= r:
                lo = mid
            else:
                hi = mid - 1
        return lo
    return [dist_of_rank((R[d + 1] - 1) >> kp) for d in range(h + 1)]


def disagreement_law(N, c, p):
    """Law of nu_c = Bin(c, 1-p) + Bin(N-c, p) on 0..N: the bits that disagree with the pre-noise majority after
    noise, for a register compressed to distance c.  Direct convolution of the nonzero supports (no FFT)."""
    a = binom.pmf(np.arange(c + 1), c, 1 - p)          # disagreeing bits that stay disagreeing
    b = binom.pmf(np.arange(N - c + 1), N - c, p)      # agreeing bits that flip
    ia, ib = np.nonzero(a)[0], np.nonzero(b)[0]
    a0, a1, b0, b1 = ia[0], ia[-1] + 1, ib[0], ib[-1] + 1
    part = np.convolve(a[a0:a1], b[b0:b1])
    law = np.zeros(N + 1)
    law[a0 + b0:a0 + b0 + len(part)] = part
    return law


def worst_case_rate(N, kp, q, rel_tol=1e-13, stable=20, max_iter=20000, keep=False):
    """Stationary crossing rate p_N of the worst-case weight chain (register N, k' compression ancillas).

    Returns dict(pN, iterations, converged, monotone) and, with keep=True, the stationary laws of the distance
    before compression (v), after compression (wc, indexed by distance 0..h) and of the post-noise disagreement
    count (nu, indexed 0..N)."""
    assert N % 2 == 1 and N >= 3 and kp >= 0
    h = (N - 1) // 2
    p = (1 - q) / 2
    c_of = worst_image(N, kp)
    cs = sorted(set(c_of))
    idx = {c: i for i, c in enumerate(cs)}
    fold = np.minimum(np.arange(N + 1), N - np.arange(N + 1))      # new distance min(nu, N - nu)
    F = np.zeros(len(cs))                                         # crossing probability Pr[nu_c > h]
    Q = np.zeros((len(cs), h + 1))                                # law of the next distance
    laws = {} if keep else None
    for c in cs:
        law = disagreement_law(N, c, p)
        F[idx[c]] = law[h + 1:].sum()
        Q[idx[c]] = np.bincount(fold, weights=law, minlength=h + 1)
        if keep:
            laws[c] = law
    group = np.array([idx[c] for c in c_of])
    v = np.zeros(h + 1)
    v[h] = 1.0                                                    # top state
    prev, run, monotone = None, 0, True
    for it in range(1, max_iter + 1):
        w = np.bincount(group, weights=v, minlength=len(cs))     # law of the compressed distance (by class)
        rate = float(w @ F)
        if prev is not None and rate > prev * (1 + 1e-10):
            monotone = False
        v_next = w @ Q
        if prev is not None and abs(rate - prev) <= rel_tol * rate:
            run += 1
            if run >= stable:
                v = v_next
                break
        else:
            run = 0
        v, prev = v_next, rate
    out = dict(pN=rate, iterations=it, converged=run >= stable, monotone=monotone)
    if keep:
        w = np.bincount(group, weights=v, minlength=len(cs))
        wc = np.zeros(h + 1)
        wc[cs] = w
        nu = np.zeros(N + 1)
        for c, wt in zip(cs, w):
            if wt > 0:
                nu += wt * laws[c]
        out.update(v=v, wc=wc, nu=nu)
    return out


def depth_from_rate(pN, eps=EPS):
    """W(eps) >= ceil((1-eps)/(2 p_N)) - 1 (Proposition S9); float above 2^52."""
    X = (1 - eps) / (2 * pN)
    return float(math.ceil(X) - 1) if X < 2 ** 52 else X - 1


# ============================================================================== Theorem S12: how large the register must be
def register_constants(N, k, q):
    """Quantities of the proof of Theorem S12: the distance a_Z and the polarization Z of the cap, the number t of terms
    kept in R(a), the gain 2 kappa of a compression, Eq. (S16), and the relative error epsilon_N of the Gaussian tails."""
    s2, root = 1 - q * q, math.sqrt(N)
    a = math.floor((N - math.sqrt(2 * k * math.log(2) / s2 * N)) / 2)
    Z = (N - 2 * a) / root
    gain = (2 * (k - 3) * math.log(2) - 2 * math.log(4 * Z) - 8 - 16 / Z ** 2
            - (2 * math.log(2) - 1) * (Z + 4 / Z) ** 4 / N)
    return a, Z, math.ceil(root / Z), gain, Z * Z / N * (2 * q * q / (3 * s2) + q * q / (18 * s2 ** 3))


def register_bounds(N, k, q, steps):
    """log2 of the bound (S17) on p_{N,M} for M = 0..steps, valid for odd N >= 16 k/(1-q^2) and k >= 4."""
    if N % 2 == 0 or N < 16 * k / (1 - q * q) or k < 4:
        raise ValueError("Theorem S12 needs k >= 4 and an odd N >= 16 k/(1-q^2)")
    gain, eps_N = register_constants(N, k, q)[3:]
    x = (q * q) ** np.arange(1, steps + 2)
    return np.arange(steps + 1) - gain / (2 * math.log(2) * (1 + eps_N)) * np.cumsum(x / (1 - x))


def crossing_probabilities(N, kp, q, steps):
    """p_{N,M} for M = 0..steps: probability that the worst-case chain, started at the largest distance, crosses at its
    step M + 1.  An independent implementation of the iteration in worst_case_rate."""
    h, p = (N - 1) // 2, (1 - q) / 2
    image = worst_image(N, kp)
    kinds = sorted(set(image))
    index = {a: i for i, a in enumerate(kinds)}
    fold = np.minimum(np.arange(N + 1), N - np.arange(N + 1))
    laws = [disagreement_law(N, a, p) for a in kinds]
    flip = np.array([law[h + 1:].sum() for law in laws])
    move = np.array([np.bincount(fold, weights=law, minlength=h + 1) for law in laws])
    group, v, out = np.array([index[a] for a in image]), np.zeros(h + 1), []
    v[h] = 1.0
    for _step in range(steps + 1):
        after = np.bincount(group, weights=v, minlength=len(kinds))
        out.append(float(after @ flip))
        v = after @ move
    return np.array(out)


# ============================================================================== true dynamics on all 2^N strings
def compression_map(N, kp, tiebreak="lex"):
    """img[x] for every register string x (as an integer, bit i = register bit i): the string of rank
    floor(j / 2^k') on the side of x, where j is the rank of x.  tiebreak="lex": ties within a distance class in
    increasing binary value on both sides (the convention of all stored data); "mirror": side 1 ordered as the bit
    complement of side 0, so that the dynamics commutes with the global flip."""
    S = 1 << N
    h = (N - 1) // 2
    x = np.arange(S, dtype=np.int64)
    w = np.zeros(S, dtype=np.int64)
    for i in range(N):
        w += (x >> i) & 1
    side = w > h
    dist = np.where(side, N - w, w)
    img = np.empty(S, dtype=np.int64)
    for s in (False, True):
        xs = x[side == s]
        key = (S - 1 - xs) if (s and tiebreak == "mirror") else xs
        order = xs[np.lexsort((key, dist[xs]))]                  # rank j = position in this order
        img[order] = order[np.arange(len(order)) >> kp]
    return img, side, dist


def apply_noise(v, N, p):
    """Independent bit flips with probability p on every register bit (N single-bit passes)."""
    for i in range(N):
        v = v.reshape(-1, 2, 1 << i)
        v = (1 - p) * v + p * v[:, ::-1, :]
    return v.reshape(-1)


def full_register_rate(N, kp, q, tiebreak="lex", rel_tol=1e-12, stable=20, max_iter=20000):
    """Exact long-run crossing rate per step of the true register dynamics (compression, then noise), on all 2^N
    strings.  Returns dict(rate, p0, p1, iterations, converged): p0, p1 are the crossing probabilities per step
    from the two sides in the stationary state, rate = 2 p0 p1 / (p0 + p1) the stationary crossing flux."""
    S = 1 << N
    p = (1 - q) / 2
    img, side, _ = compression_map(N, kp, tiebreak)
    pi = np.zeros(S)
    pi[0] = pi[S - 1] = 0.5                                       # one pole on each side
    prev, run = None, 0
    for it in range(1, max_iter + 1):
        parts, cross, mass = [], [], []
        for s in (False, True):
            part = np.where(side == s, pi, 0.0)
            mass.append(part.sum())
            out = apply_noise(np.bincount(img, weights=part, minlength=S), N, p)
            cross.append(out[side != s].sum())                    # probability carried across the middle
            parts.append(out)
        p0, p1 = cross[0] / mass[0], cross[1] / mass[1]
        rate = 2 * p0 * p1 / (p0 + p1)
        new = parts[0] + parts[1]
        m0, m1 = new[~side].sum(), new[side].sum()
        t0, t1 = p1 / (p0 + p1), p0 / (p0 + p1)                   # stationary masses of the two sides
        pi = np.where(side, new * (t1 / m1), new * (t0 / m0))
        if prev is not None and abs(rate - prev) <= rel_tol * rate:
            run += 1
            if run >= stable:
                break
        else:
            run = 0
        prev = rate
    return dict(rate=float(rate), p0=float(p0), p1=float(p1), iterations=it, converged=run >= stable)


# ============================================================================== the computation
Q09_N = [7, 9, 11, 13, 15, 17, 33, 65, 101, 201, 401, 801, 1601, 3201, 6401]
VAL_Q, VAL_K, VAL_N = (0.5, 0.7, 0.9), (4, 5, 6), (7, 9, 11, 13, 15, 17)


def chain_row(N, k, q):
    t0 = time.time()
    r = worst_case_rate(N, k - 3, q)
    return dict(q=q, k=k, N=N, pN=r["pN"], log2_inv_pN=math.log2(1 / r["pN"]), W=depth_from_rate(r["pN"]),
                iterations=r["iterations"], converged=r["converged"], monotone=r["monotone"],
                seconds=round(time.time() - t0, 2))


def validation_row(q, k, N, bound=None):
    t0 = time.time()
    tr = full_register_rate(N, k - 3, q)
    if bound is None:
        bound = worst_case_rate(N, k - 3, q)["pN"]
    r = copies_r(k)
    return dict(q=q, k=k, N=N, true_rate=tr["rate"], true_p0=tr["p0"], true_p1=tr["p1"], bound=bound,
                ratio=bound / tr["rate"], copies_r=r, copies_pr=copies_pr(r, q), iterations=tr["iterations"],
                converged=tr["converged"], seconds=round(time.time() - t0, 2))


def slope(rows, last=3):
    """Local slope of log2(1/p_N) per fresh qubit, averaged over the last `last` steps in k."""
    rows = sorted(rows, key=lambda r: r["k"])
    a, b = rows[-1 - last], rows[-1]
    return (b["log2_inv_pN"] - a["log2_inv_pN"]) / (b["k"] - a["k"])


def compute(log=print):
    t_start = time.time()
    D = dict(meta=dict(script="paper/prl-source/sim/collective_memory.py", command="python3 collective_memory.py",
                       eps=EPS, tiebreak="lex", numpy=np.__version__, scipy=scipy.__version__,
                       mpmath=mpm.__version__, python=sys.version.split()[0],
                       precision="float64 chains (direct convolution, no FFT); mpmath 50 digits for Theorem S7",
                       randomness="none"))
    # (a) rates
    D["rates"] = [dict(q=q, copies=copies_rate(q), lower=lower_rate(q), upper=upper_rate(q),
                       ratio=upper_rate(q) / lower_rate(q), factor_lower=2 ** lower_rate(q))
                  for q in (0.3, 0.5, 0.7, 0.9)]
    qq = np.round(np.arange(0.01, 0.9901, 0.005), 4)
    D["rates_curve"] = dict(q=qq.tolist(), copies=[copies_rate(q) for q in qq], lower=[lower_rate(q) for q in qq],
                            upper=[upper_rate(q) for q in qq])
    # (b) q = 0.9, k = 4..13, all register sizes
    D["finite_q09"] = []
    for k in range(4, 14):
        for N in Q09_N:
            D["finite_q09"].append(chain_row(N, k, 0.9))
        log(f"  q=0.9 k={k}: N=6401 p_N={D['finite_q09'][-1]['pN']:.4g}  ({time.time() - t_start:.0f} s)")
    # (c) N = 6401 for q = 0.3, 0.5, 0.7 and k = 4..15 (q = 0.9 from (b)); slopes per fresh qubit
    D["finite_6401"] = {"0.9": [r for r in D["finite_q09"] if r["N"] == 6401]}
    for q in (0.3, 0.5, 0.7):
        D["finite_6401"][str(q)] = [chain_row(6401, k, q) for k in range(4, 16)]
        log(f"  q={q}: N=6401 done ({time.time() - t_start:.0f} s)")
    for row in D["rates"]:
        row["slope_6401"] = slope(D["finite_6401"][str(row["q"])])
    # (d) validation against the true dynamics
    bounds = {(r["k"], r["N"]): r["pN"] for r in D["finite_q09"]}
    D["validation"] = []
    for q in VAL_Q:
        for k in VAL_K:
            for N in VAL_N:
                D["validation"].append(validation_row(q, k, N, bounds.get((k, N)) if q == 0.9 else None))
        log(f"  validation q={q} done ({time.time() - t_start:.0f} s)")
    # (e) Theorem S7, the one-step ceiling and repaired copies versus k
    D["theorem"] = {str(q): [theorem_bound(k, q) for k in range(4, 32)] for q in (0.9, 0.5)}
    D["theorem_curve"] = {}
    for q in (0.9, 0.5):
        ks, l10 = theorem_curve(q, 4.0, 31.0)
        D["theorem_curve"][str(q)] = dict(k=np.round(ks, 4).tolist(), log10W=l10.tolist())
    D["upper"] = {str(q): dict(k=list(range(1, 32)), log10W=[upper_bound_log10W(k, q) for k in range(1, 32)],
                               log2_inv_delta=[log2_inv_delta(k, q) for k in range(1, 32)]) for q in (0.9, 0.5)}
    D["copies"] = {str(q): dict(k=list(range(3, 32, 2)), r=list(range(1, 30, 2)),
                                pr=[copies_pr(r, q) for r in range(1, 30, 2)],
                                W=[copies_depth(r, q) for r in range(1, 30, 2)]) for q in (0.9, 0.5)}
    # (f) stationary laws of the signed polarization, N = 6401, k = 8, q = 0.9
    N, k, q = 6401, 8, 0.9
    r = worst_case_rate(N, k - 3, q, keep=True)
    yc = (N - 2 * np.arange((N - 1) // 2 + 1)) / math.sqrt(N)
    yn = (N - 2 * np.arange(N + 1)) / math.sqrt(N)
    keep_c, keep_n = r["wc"] > 1e-60, r["nu"] > 1e-60
    D["distribution"] = dict(N=N, k=k, q=q, pN=r["pN"], dy=2 / math.sqrt(N),
                             y_compressed=yc[keep_c].tolist(), log10p_compressed=np.log10(r["wc"][keep_c]).tolist(),
                             y_noise=yn[keep_n].tolist(), log10p_noise=np.log10(r["nu"][keep_n]).tolist(),
                             lost=float(r["nu"][(N - 1) // 2 + 1:].sum()),
                             mean_y2_noise=float((r["nu"] * yn ** 2).sum()),
                             mean_y2_compressed=float((r["wc"] * yc ** 2).sum()))
    D["meta"]["seconds"] = round(time.time() - t_start, 1)
    return D


# ============================================================================== quoted numbers
def quoted(D):
    """Every number of the text that comes from this script, from the data dict D."""
    f9 = {(r["k"], r["N"]): r for r in D["finite_q09"]}
    th9 = {t["k"]: t for t in D["theorem"]["0.9"]}
    r09 = next(r for r in D["rates"] if r["q"] == 0.9)
    big = f9[(13, 6401)]
    Q = dict(
        W_k5_N17=f9[(5, 17)]["W"], pN_k5_N17=f9[(5, 17)]["pN"],
        W_k5_N6401=f9[(5, 6401)]["W"],
        W_k13_N6401=big["W"], pN_k13_N6401=big["pN"], log2_inv_pN_k13_N6401=big["log2_inv_pN"],
        exponent_fraction_k13={str(N): f9[(13, N)]["log2_inv_pN"] / big["log2_inv_pN"] for N in (801, 1601, 3201)},
        W_k13_by_N={str(N): f9[(13, N)]["W"] for N in (801, 1601, 3201, 6401)},
        copies_W_k5=copies_depth(3, 0.9), copies_W_k13=copies_depth(11, 0.9),
        copies_pr_k5=copies_pr(3, 0.9), copies_pr_k13=copies_pr(11, 0.9),
        theorem_W_k4=th9[4]["W"], theorem_W_k5=th9[5]["W"], theorem_W_k6=th9[6]["W"], theorem_W_k13=th9[13]["W"],
        theorem_kappa_k5=th9[5]["kappa"], theorem_x_k5=th9[5]["x_k"], theorem_kappa_k13=th9[13]["kappa"],
        theorem_kappa_bits_k13=th9[13]["kappa_bits"],
        theorem_factor_log2={f"{k}->{k + 1}": (th9[k + 1]["kappa"] - th9[k]["kappa"]) * r09["lower"] / math.log(2)
                             for k in range(4, 13)},
        ratio_collective_N17_to_copies_k5=f9[(5, 17)]["W"] / copies_depth(3, 0.9),
        ratio_theorem_to_copies_k5=th9[5]["W"] / copies_depth(3, 0.9),
        slope_6401={str(r["q"]): r["slope_6401"] for r in D["rates"]},
        rates={str(r["q"]): dict(copies=r["copies"], lower=r["lower"], upper=r["upper"], ratio=r["ratio"],
                                 factor_lower=r["factor_lower"]) for r in D["rates"]},
        distribution_mean_y2=dict(noise=D["distribution"]["mean_y2_noise"],
                                  compressed=D["distribution"]["mean_y2_compressed"]),
        validation_max_ratio=max(v["ratio"] for v in D["validation"]),
        validation_min_ratio=min(v["ratio"] for v in D["validation"]),
        validation_all_below=all(v["true_rate"] <= v["bound"] * (1 + 1e-9) for v in D["validation"]),
    )
    return Q


def report(D, Q):
    print("\nRates per fresh qubit (bits): q, copies alpha/ln2, lower Lambda(q^2), upper q^2/(1-q^2)^2, ratio, "
          "2^Lambda, slope of log2(1/p_N) at N=6401 (last three k)")
    for r in D["rates"]:
        print(f"  q={r['q']}: {r['copies']:.4f}  {r['lower']:.4f}  {r['upper']:.4f}  {r['ratio']:.3f}  "
              f"{r['factor_lower']:.4g}  {r['slope_6401']:.3f}")
    print("\nq=0.9 worst-case chain: p_N and W >= ceil((1-eps)/(2 p_N)) - 1")
    f9 = {(r["k"], r["N"]): r for r in D["finite_q09"]}
    for k in range(4, 14):
        print(f"  k={k:2d}: " + "  ".join(f"N={N}:{f9[(k, N)]['pN']:.4g}" for N in (7, 11, 17, 101, 801, 6401))
              + f"  | W(6401) >= {f9[(k, 6401)]['W']:.4g}")
    print("\nTheorem S7, q=0.9 (k, x_k, kappa, kappa/ln2, W):")
    for t in D["theorem"]["0.9"][:10]:
        print(f"  k={t['k']:2d}  x_k={t['x_k']:.4f}  kappa={t['kappa']:.4f}  kappa/ln2={t['kappa_bits']:.3f}  W>={t['W']:.4g}")
    print("Theorem S7, q=0.5 (k, W):", [(t["k"], t["W"]) for t in D["theorem"]["0.5"][:12]])
    print("\nValidation (q, k, N, true rate, bound p_N, bound/true, copies r, copies p_r, iterations):")
    for v in D["validation"]:
        print(f"  {v['q']}  {v['k']}  {v['N']:2d}  {v['true_rate']:.4e}  {v['bound']:.4e}  {v['ratio']:6.2f}  "
              f"{v['copies_r']}  {v['copies_pr']:.3e}  {v['iterations']}")
    d = D["distribution"]
    print(f"\nStationary laws N={d['N']}, k={d['k']}, q={d['q']}: p_N={d['pN']:.4g}, mass at y<0 = {d['lost']:.4g}, "
          f"<y^2> after compression {d['mean_y2_compressed']:.3f}, after noise {d['mean_y2_noise']:.3f}")
    print("\nQUOTED NUMBERS")
    for key, val in Q.items():
        print(f"  {key}: {val}")


# ============================================================================== --check (reproduce_paper.py)
def check():
    """Recompute the quoted numbers and the small validation rows; compare with collective_memory.json."""
    D = json.loads(OUT.read_text())
    f9 = {(r["k"], r["N"]): r for r in D["finite_q09"]}
    fails = []

    def close(a, b, rtol, what):
        if not math.isclose(a, b, rel_tol=rtol):
            fails.append(f"{what}: recomputed {a!r} vs stored {b!r}")

    for k, N in [(5, 17), (6, 17), (5, 7), (6, 7), (13, 801), (13, 1601), (13, 3201), (13, 6401), (10, 6401),
                 (11, 6401), (12, 6401)]:
        close(worst_case_rate(N, k - 3, 0.9)["pN"], f9[(k, N)]["pN"], 1e-9, f"p_N(k={k}, N={N})")
    for v in D["validation"]:
        if v["N"] <= 13:
            close(full_register_rate(v["N"], v["k"] - 3, v["q"])["rate"], v["true_rate"], 1e-8,
                  f"true rate (q={v['q']}, k={v['k']}, N={v['N']})")
    for t in D["theorem"]["0.9"][:10]:
        if theorem_bound(t["k"], 0.9)["W"] != t["W"]:
            fails.append(f"Theorem S7 k={t['k']}")
    Q = quoted(D)
    assert Q["W_k5_N17"] == 1476, Q["W_k5_N17"]
    assert 2.8e30 <= Q["W_k13_N6401"] < 2.9e30, Q["W_k13_N6401"]
    # "At eps = 0.98, where the bit can still be read with 1% error": W >= ceil((1 - eps)/(2 p_N)) - 1
    assert math.ceil(0.02 / (2 * Q["pN_k5_N17"])) - 1 == 29 and 5.7e28 <= 0.02 / (2 * Q["pN_k13_N6401"]) < 5.8e28
    assert Q["theorem_W_k5"] == 949, Q["theorem_W_k5"]
    assert all(v["true_rate"] <= v["bound"] * (1 + 1e-9) for v in D["validation"]), "true rate above bound"
    assert all(r["converged"] and r["monotone"] for r in D["finite_q09"]), "chain did not converge"
    assert all(v["converged"] for v in D["validation"]), "validation did not converge"
    fr = Q["exponent_fraction_k13"]
    assert (round(fr["801"], 3), round(fr["1601"], 3), round(fr["3201"], 3)) == (0.897, 0.948, 0.981), fr
    assert abs(Q["slope_6401"]["0.9"] - 10.05) < 0.01, Q["slope_6401"]
    assert round(Q["copies_W_k5"]) == 308 and abs(Q["copies_W_k13"] / 3.9e5 - 1) < 0.01, Q
    # the finite-register memories never exceed the one-step ceiling (nor Theorem S4, see exact_rate.py)
    for r in D["finite_q09"] + sum(D["finite_6401"].values(), []):
        assert math.log10(r["W"]) <= upper_bound_log10W(r["k"], r["q"]), r
    if fails:
        raise SystemExit("collective_memory --check FAILED:\n  " + "\n  ".join(fails))
    print("collective_memory --check: all recomputed values agree with collective_memory.json; "
          "quoted numbers and bounds asserted.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        check()
    else:
        D = compute()
        D["quoted"] = quoted(D)
        OUT.write_text(json.dumps(D, indent=1) + "\n")
        report(D, D["quoted"])
        print(f"\nwrote {OUT.name} ({D['meta']['seconds']} s)")
