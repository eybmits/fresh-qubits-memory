#!/usr/bin/env python3
"""The algorithmic-cooling reservoir of Theorems S7 and S10 (called "collective memory" in earlier versions): rates,
exact finite-register bounds, and their validation.

Writes collective_memory.json (read by figures/fig3a.py, fig4bc.py, figS.py and figS3.py) and prints every number that the Letter
and the Supplemental Material quote about this reservoir.

    python3 collective_memory.py            full computation (one to two minutes on 8 cores), writes collective_memory.json
    python3 collective_memory.py --check    recomputes the quoted numbers and the validation rows with N <= 13, compares
                                            them with collective_memory.json, and asserts the statements of the text (used
                                            by scripts/reproduce_paper.py)

Construction (Supplemental Material, Sec. V).  The register holds N bits, N odd, h = (N-1)/2; the stored bit is the
majority.  Every time step brings k fresh qubits in |0>, and the unitary depends on the input.  For a bit b, the 2^N
strings are ordered by the number w of their wrong bits, those that differ from b; the strings with w wrong bits occupy the
positions R(w) <= j < R(w+1), R(w) = sum_{i<w} C(N, i), and those with majority b are the first half.  The compression
toward b maps the string at position j to the string at position floor(j / 2^k) and writes j mod 2^k into the fresh
qubits, which are discarded at the next step and so carry entropy out.  An input that stores b compresses toward b; a
blank input compresses toward the present majority and therefore preserves it.  Depolarizing noise D_q then flips every
register bit independently with p = (1-q)/2.  In versions before 22 December 2026 (v2d), three of the k input qubits
controlled the storing and only k' = k - 3 took part in the compression.

Worst-case chain (rigorous bound for every N).  While the input keeps storing b, compression leads from w wrong bits to
at most c(w), the number of wrong bits at position floor((R(w+1)-1) / 2^k), and noise from a wrong bits to
Bin(a, 1-p) + Bin(N-a, p), which increases stochastically with a.  The chain started with w = N wrong bits therefore bounds
the register from above, and the probability p_{N,M} that its majority is wrong after M steps decreases with M to the
stationary value p_N (every iterate is itself an upper bound).  Blank inputs act like inputs that store b until the
majority is wrong for the first time, so the register remembers W(eps) >= ceil((1-eps)/(2 p_N)) - 1 steps.  All
probabilities are sums of positive terms (direct convolution, no FFT), so values as small as 1e-31 carry no
cancellation error.

Validation (true dynamics).  true_error evolves the probability vector of all 2^N register strings under a constant
input and returns the stationary probability of a wrong majority.  exact_depth follows the two echo states of
Proposition S8 on all n = N + k qubits (diagonal in the computational basis) and returns the number of blank steps for
which their trace distance exceeds eps, a lower bound on the memory depth of this reservoir.  Ties are broken by the
binary value of the string of wrong bits, so that b = 0 and b = 1 are mirror images.

Units: rates in bits per fresh qubit; W in time steps; eps = 0.01 unless stated.  Numeric precision: NumPy float64 for
the chains (binomial laws from scipy.stats.binom), mpmath with 50 digits for Theorem S7.  The "ceiling" computed here is the
one-step upper bound of the version of 12 December 2026; it is valid but weaker than Theorem S4, which exact_rate.py
evaluates.  No randomness is used.
"""
import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")                         # one thread per worker process

import numpy as np
import scipy
from scipy.special import log_ndtr, ndtri_exp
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
    """Algorithmic-cooling reservoir, Theorem S7: Lambda(q^2) bits per fresh qubit, asymptotically."""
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


# ============================================================================== Theorem S7: the algorithmic-cooling reservoir
def theorem_bound(k, q, eps=EPS, dps=50):
    """Theorem S7: W_{q,k}(eps) >= ceil((1-eps)/2 exp(kappa_k Lambda(q^2)) - 1), kappa_k = y_k^2/2, PhiBar(y_k) = 2^-(k+1)
    (standard Gaussian tail), k >= 1.  Returns a dict with the exact integer W."""
    with mpm.workdps(dps):
        t = -(k + 1) * mpm.log(2)
        yk = mpm.findroot(lambda z: mpm.log(mpm.erfc(z / mpm.sqrt(2)) / 2) - t, -float(ndtri_exp(float(t))))
        kappa = yk ** 2 / 2
        x = mpm.mpf(q) ** 2
        L, m = mpm.mpf(0), 1
        while True:
            term = x ** m / (1 - x ** m)
            L += term
            if term < mpm.mpf(10) ** (-dps + 5):
                break
            m += 1
        W = max(int(mpm.ceil((1 - mpm.mpf(eps)) / 2 * mpm.exp(kappa * L) - 1)), 0)
        return dict(k=k, q=q, y_k=float(yk), kappa=float(kappa), kappa_bits=float(kappa / mpm.log(2)),
                    W=W, log10W=float(mpm.log10(W)) if W > 0 else None, log2W=float(mpm.log(W, 2)) if W > 0 else None)


def theorem_curve(q, kmin=1.0, kmax=16.0, step=0.05, eps=EPS):
    """The bound of Theorem S7 for real k (for plotting): log10[(1-eps)/2 exp(kappa Lambda) - 1] where it exceeds 1 step."""
    ks = np.arange(kmin, kmax + 1e-9, step)
    e = math.log((1 - eps) / 2) + ndtri_exp(-(ks + 1) * math.log(2)) ** 2 / 2 * lower_rate(q)
    keep = e > math.log(2)
    return ks[keep], (e[keep] + np.log1p(-np.exp(-e[keep]))) / math.log(10)


# ============================================================================== error-correcting reservoir, that is, repaired copies (Supplemental Sec. IV)
def copies_pr(r, q):
    """Per-step error of a majority of r copies: Pr[Bin(r, p) > r/2], p = (1-q)/2."""
    p = (1 - q) / 2
    return sum(math.comb(r, j) * p ** j * (1 - p) ** (r - j) for j in range(r // 2 + 1, r + 1))


def copies_depth(r, q, eps=EPS):
    """Memory depth of repaired copies read out on one qubit (as in Fig. 4b): ln(q/eps) / -ln(1 - 2 p_r)."""
    return math.log(q / eps) / -math.log1p(-2 * copies_pr(r, q))


# ============================================================================== worst-case chain of the number of wrong bits
def position_offsets(N):
    """R[w] = sum_{i<w} C(N, i) for w = 0, ..., N+1 (exact integers); R[h+1] = 2^(N-1), R[N+1] = 2^N."""
    R = [0]
    for i in range(N + 1):
        R.append(R[-1] + math.comb(N, i))
    return R


def worst_image(N, k):
    """c(w), w = 0..N: wrong bits of the string at position floor((R(w+1) - 1) / 2^k), the worst image of w wrong bits."""
    R = position_offsets(N)

    def wrong_bits(j):              # largest w with R[w] <= j (the number of wrong bits is nondecreasing in the position)
        lo, hi = 0, N
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if R[mid] <= j:
                lo = mid
            else:
                hi = mid - 1
        return lo
    return [wrong_bits((R[w + 1] - 1) >> k) for w in range(N + 1)]


def disagreement_law(N, a, p):
    """Law of Bin(a, 1-p) + Bin(N-a, p) on 0..N: the number of wrong bits after noise, for a register with a wrong bits
    before.  Direct convolution of the nonzero supports (no FFT)."""
    u = binom.pmf(np.arange(a + 1), a, 1 - p)          # wrong bits that stay wrong
    v = binom.pmf(np.arange(N - a + 1), N - a, p)      # right bits that flip
    iu, iv = np.nonzero(u)[0], np.nonzero(v)[0]
    u0, u1, v0, v1 = iu[0], iu[-1] + 1, iv[0], iv[-1] + 1
    part = np.convolve(u[u0:u1], v[v0:v1])
    law = np.zeros(N + 1)
    law[u0 + v0:u0 + v0 + len(part)] = part
    return law


def worst_case_error(N, k, q, rel_tol=1e-13, stable=20, max_iter=20000, keep=False):
    """Stationary probability p_N that the worst-case chain (register N, k fresh qubits) has a wrong majority.

    Returns dict(pN, iterations, converged, monotone) and, with keep=True, the stationary laws of the number of wrong
    bits after compression (wc) and after noise (nu), both indexed 0..N."""
    assert N % 2 == 1 and k >= 1
    h, p = (N - 1) // 2, (1 - q) / 2
    c_of = worst_image(N, k)
    assert max(c_of) <= h                                     # compression always restores the majority
    cs = sorted(set(c_of))
    idx = {c: i for i, c in enumerate(cs)}
    laws = np.array([disagreement_law(N, c, p) for c in cs])
    F = laws[:, h + 1:].sum(1)                                # probability of a wrong majority after noise
    group = np.array([idx[c] for c in c_of])
    v = np.zeros(N + 1)
    v[N] = 1.0                                                # start: all bits wrong
    prev, run, monotone = None, 0, True
    for it in range(1, max_iter + 1):
        w = np.bincount(group, weights=v, minlength=len(cs))  # law of the wrong bits after compression (by class)
        rate = float(w @ F)
        if prev is not None and rate > prev * (1 + 1e-10):
            monotone = False
        run = run + 1 if prev is not None and abs(rate - prev) <= rel_tol * rate else 0
        v, prev = w @ laws, rate
        if run >= stable:
            break
    out = dict(pN=rate, iterations=it, converged=run >= stable, monotone=monotone)
    if keep:
        wc = np.zeros(N + 1)
        wc[cs] = np.bincount(group, weights=v, minlength=len(cs))
        out.update(wc=wc, nu=wc[cs] @ laws)
    return out


def depth_from_error(pN, eps=EPS):
    """W(eps) >= ceil((1-eps)/(2 p_N)) - 1 (Proposition S8); float above 2^52."""
    X = (1 - eps) / (2 * pN)
    return float(math.ceil(X) - 1) if X < 2 ** 52 else X - 1


# ============================================================================== Theorem S10: how large the register must be
def register_constants(N, k, q):
    """Quantities of the proof of Theorem S10: the number a_max of wrong bits at the largest polarization z_max, the gain
    2 kappa of a compression, and the relative correction zeta of the Gaussian exponents."""
    s2, root = 1 - q * q, math.sqrt(N)
    a = math.floor((N - math.sqrt(2 * k * math.log(2) / s2 * N)) / 2)
    z = (N - 2 * a) / root
    # 2^N e^(-N D)/(N+1) <= R(a) <= 2^(N-k) e^(-y_+^2/2) with 2 N D <= u^2 + 2 u^4/N, u = z + 2/sqrt(N)
    gain = 2 * k * math.log(2) - 2 * math.log(N + 1) - 4 * z / root - 4 / N - 2 * (z + 2 / root) ** 4 / N
    return a, z, gain, q * q * z * z / N * (2 / (3 * s2) + 1 / (18 * s2 ** 3))


def register_bounds(N, k, q, steps):
    """log2 of the bound (S13) on p_{N,M} for M = 1..steps with explicit constants, for odd N >= 16 k/(1-q^2) and k >= 2."""
    if N % 2 == 0 or N < 16 * k / (1 - q * q) or k < 2:
        raise ValueError("the proof of Theorem S10 needs k >= 2 and an odd N >= 16 k/(1-q^2)")
    gain, zeta = register_constants(N, k, q)[2:]
    x = (q * q) ** np.arange(1, steps + 1)
    return np.arange(steps) - gain / (2 * math.log(2) * (1 + zeta)) * np.cumsum(x / (1 - x))


def error_probabilities(N, k, q, steps):
    """p_{N,M} for M = 1..steps: probability that the worst-case chain, started with N wrong bits, has a wrong majority after
    M steps.  An independent implementation of the iteration in worst_case_error."""
    h, p = (N - 1) // 2, (1 - q) / 2
    image, law, out = worst_image(N, k), {}, []
    v = {N: 1.0}
    for _step in range(steps):
        after = {}
        for w, weight in v.items():
            after[image[w]] = after.get(image[w], 0.0) + weight
        total = np.zeros(N + 1)
        for a, weight in after.items():
            if a not in law:
                law[a] = disagreement_law(N, a, p)
            total += weight * law[a]
        out.append(float(total[h + 1:].sum()))
        v = {int(w): total[w] for w in np.nonzero(total)[0]}
    return np.array(out)


# ============================================================================== true dynamics on all strings
def string_order(N, b=0):
    """order[j] = the register string (integer, bit i = register bit i) at position j of the compression toward b."""
    x = np.arange(1 << N, dtype=np.int64)
    w = sum((x >> i) & 1 for i in range(N))
    order = x[np.lexsort((x, w))]                              # wrong bits relative to b = 0, ties by binary value
    return order if b == 0 else (1 << N) - 1 - order


def compression_maps(N, k, fixed_unitary=False):
    """Images of the register strings under the inputs that store 0 and 1 and under a blank input, as basis states
    g + 2^k v' of the k fresh qubits (g) and the register (v').  fixed_unitary=True: the variant for k >= 2 in which the
    three inputs prepare different basis states and one permutation performs all maps; stored bits then use the positions
    2^(N-1-k) + floor(j / 2^k), which blank inputs leave free."""
    S, K, j = 1 << N, 1 << k, np.arange(1 << N, dtype=np.int64)
    out = {}
    toward = []
    for b in (0, 1):
        order = string_order(N, b)
        image = np.empty(S, dtype=np.int64)
        image[order] = j % K + K * order[j // K]
        toward.append(image)
        out[b] = image
        if fixed_unitary:
            out[b] = np.empty(S, dtype=np.int64)
            out[b][order] = j % K + K * order[(S >> (k + 1)) + j // K]
    majority = sum((j >> i) & 1 for i in range(N)) > N // 2
    out["blank"] = np.where(majority, toward[1], toward[0])
    for image in out.values():                                 # every map is injective, hence part of a permutation
        assert len(np.unique(image)) == S
    if fixed_unitary:                                          # and so are the three maps together
        assert k >= 2 and N > k and len(np.unique(np.concatenate(list(out.values())))) == 3 * S
    return out, majority


def apply_noise(v, N, p):
    """Independent bit flips with probability p on every one of N bits (N single-bit passes)."""
    for i in range(N):
        v = v.reshape(-1, 2, 1 << i)
        v = (1 - p) * v + p * v[:, ::-1, :]
    return v.reshape(-1)


def true_error(N, k, q, rel_tol=1e-12, stable=20, max_iter=20000):
    """Exact stationary probability of a wrong majority while the input keeps storing the same bit, from the Markov chain
    on all 2^N register strings.  Returns dict(error, iterations, converged)."""
    S, p = 1 << N, (1 - q) / 2
    order = string_order(N)
    image = np.empty(S, dtype=np.int64)
    image[order] = order[np.arange(S) >> k]
    wrong = sum((np.arange(S) >> i) & 1 for i in range(N)) > N // 2
    v = np.zeros(S)
    v[0] = 1.0
    prev, run = None, 0
    for it in range(1, max_iter + 1):
        v = apply_noise(np.bincount(image, weights=v, minlength=S), N, p)
        error = float(v[wrong].sum())
        run = run + 1 if prev is not None and abs(error - prev) <= rel_tol * error else 0
        prev = error
        if run >= stable:
            break
    return dict(error=error, iterations=it, converged=run >= stable)


def exact_depth(N, k, q, eps=EPS, fixed_unitary=False, washout=3000):
    """The two histories of Proposition S8, followed on all n = N + k qubits: returns the smallest number L of blank steps
    after which the two echo states are within trace distance eps, a lower bound on W(eps), and the distance at L = 0."""
    maps, _majority = compression_maps(N, k, fixed_unitary)
    n, S, K, p = N + k, 1 << N, 1 << k, (1 - q) / 2

    def step(register, name):                                  # law of all n qubits after the unitary and the noise
        full = np.zeros(1 << n)
        full[maps[name]] = register
        return apply_noise(full, n, p)

    state = []
    for b in (0, 1):
        register = np.full(S, 1.0 / S)
        for _t in range(washout):                              # echo state of the constant input b
            new = step(register, b).reshape(S, K).sum(1)
            done = np.abs(new - register).sum() < 1e-15
            register = new
            if done:
                break
        state.append(step(register, b))
    distance = first = 0.5 * float(np.abs(state[0] - state[1]).sum())
    L = 0
    while distance > eps:
        state = [step(s.reshape(S, K).sum(1), "blank") for s in state]
        distance = 0.5 * float(np.abs(state[0] - state[1]).sum())
        L += 1
    return dict(N=N, k=k, n=n, q=q, W=L, distance_after_storing=first, fixed_unitary=fixed_unitary)


# ============================================================================== the computation
Q09_N = [7, 9, 11, 13, 15, 17, 33, 65, 101, 201, 401, 801, 1601, 3201, 6401]
Q09_K = range(1, 14)
VAL_Q, VAL_K, VAL_N = (0.5, 0.7, 0.9), (1, 2, 3), (7, 9, 11, 13, 15, 17)
EXACT = [(3, 1), (5, 1), (7, 1), (9, 1), (3, 2), (5, 2), (7, 2), (3, 3), (5, 3)]        # (N, k), q = 0.9


def chain_row(job):
    N, k, q = job
    r = worst_case_error(N, k, q)
    return dict(q=q, k=k, N=N, pN=r["pN"], log2_inv_pN=math.log2(1 / r["pN"]), W=depth_from_error(r["pN"]),
                iterations=r["iterations"], converged=r["converged"], monotone=r["monotone"])


def validation_row(job):
    q, k, N = job
    tr, bound = true_error(N, k, q), worst_case_error(N, k, q)["pN"]
    return dict(q=q, k=k, N=N, true_error=tr["error"], bound=bound, ratio=bound / tr["error"], iterations=tr["iterations"],
                converged=tr["converged"])


def exact_row(job):
    return exact_depth(*job)


def slope(rows, last=10, steps=3):
    """Mean slope of log2(1/p_N) per fresh qubit between k = last - steps and k = last."""
    p = {r["k"]: r["log2_inv_pN"] for r in rows}
    return (p[last] - p[last - steps]) / steps


def compute(workers=8):
    t_start = time.time()
    D = dict(meta=dict(script="paper/prl-source/sim/collective_memory.py", command="python3 collective_memory.py",
                       eps=EPS, ties="binary value of the string of wrong bits", numpy=np.__version__, scipy=scipy.__version__,
                       mpmath=mpm.__version__, python=sys.version.split()[0],
                       precision="float64 chains (direct convolution, no FFT); mpmath 50 digits for Theorem S7",
                       randomness="none"))
    # (a) rates
    D["rates"] = [dict(q=q, copies=copies_rate(q), lower=lower_rate(q), upper=upper_rate(q),
                       ratio=upper_rate(q) / lower_rate(q), factor_lower=2 ** lower_rate(q))
                  for q in (0.3, 0.5, 0.7, 0.9)]
    # (b) q = 0.9, k = 1..13, all register sizes; (c) N = 6401 for the other q (at q = 0.99, p_N falls below the range
    # of float64 beyond k = 2); (d) validation; (e) exact depths
    jobs = [(N, k, 0.9) for k in Q09_K for N in Q09_N]
    other = [(6401, k, q) for q in (0.3, 0.5, 0.7) for k in range(1, 11)] + [(6401, k, 0.99) for k in (1, 2)]
    val = [(q, k, N) for q in VAL_Q for k in VAL_K for N in VAL_N]
    exact = [(N, k, 0.9) for N, k in EXACT] + [(N, 2, 0.9, EPS, True) for N in (3, 5, 7)]
    with ProcessPoolExecutor(max_workers=workers) as pool:    # one queue, the longest jobs first, for an even load
        slow = {v: pool.submit(validation_row, v) for v in sorted(val, key=lambda v: -v[2]) if v[2] >= 15}
        chains = {j: pool.submit(chain_row, j) for j in sorted(jobs + other, key=lambda j: -j[0])}
        slow.update({v: pool.submit(validation_row, v) for v in val if v not in slow})
        depths = [pool.submit(exact_row, e) for e in exact]
        D["finite_q09"] = [chains[j].result() for j in jobs]
        D["finite_6401"] = {"0.9": [r for r in D["finite_q09"] if r["N"] == 6401]}
        for q in (0.3, 0.5, 0.7, 0.99):
            D["finite_6401"][str(q)] = [chains[j].result() for j in other if j[2] == q]
        D["validation"] = [slow[v].result() for v in val]
        D["exact"] = [d.result() for d in depths[:len(EXACT)]]
        D["exact_fixed_unitary"] = [d.result() for d in depths[len(EXACT):]]
    for row in D["rates"]:
        row["slope_6401"] = slope(D["finite_6401"][str(row["q"])])
    # (f) Theorem S7, the one-step ceiling and repaired copies versus k
    D["theorem"] = {str(q): [theorem_bound(k, q) for k in range(1, 32)] for q in (0.9, 0.5)}
    D["theorem_curve"] = {}
    for q in (0.9, 0.5):
        ks, l10 = theorem_curve(q, 1.0, 31.0)
        D["theorem_curve"][str(q)] = dict(k=np.round(ks, 4).tolist(), log10W=l10.tolist())
    D["upper"] = {str(q): dict(k=list(range(1, 32)), log10W=[upper_bound_log10W(k, q) for k in range(1, 32)],
                               log2_inv_delta=[log2_inv_delta(k, q) for k in range(1, 32)]) for q in (0.9, 0.5)}
    D["copies"] = {str(q): dict(k=list(range(3, 32, 2)), r=list(range(1, 30, 2)),
                                pr=[copies_pr(r, q) for r in range(1, 30, 2)],
                                W=[copies_depth(r, q) for r in range(1, 30, 2)]) for q in (0.9, 0.5)}
    # (g) stationary laws of the polarization, N = 6401, k = 5, q = 0.9
    N, k, q = 6401, 5, 0.9
    r = worst_case_error(N, k, q, keep=True)
    y = (N - 2 * np.arange(N + 1)) / math.sqrt(N)
    keep_c, keep_n = r["wc"] > 1e-60, r["nu"] > 1e-60
    D["distribution"] = dict(N=N, k=k, q=q, pN=r["pN"], dy=2 / math.sqrt(N),
                             y_compressed=y[keep_c].tolist(), log10p_compressed=np.log10(r["wc"][keep_c]).tolist(),
                             y_noise=y[keep_n].tolist(), log10p_noise=np.log10(r["nu"][keep_n]).tolist(),
                             lost=float(r["nu"][(N - 1) // 2 + 1:].sum()), lowest_compressed=float(y[keep_c].min()))
    D["meta"]["seconds"] = round(time.time() - t_start, 1)
    return D


# ============================================================================== quoted numbers
def quoted(D):
    """Every number of the text that comes from this script, from the data dict D."""
    f9 = {(r["k"], r["N"]): r for r in D["finite_q09"]}
    th9 = {t["k"]: t for t in D["theorem"]["0.9"]}
    big = f9[(10, 6401)]
    return dict(
        W_N6401={str(k): f9[(k, 6401)]["W"] for k in Q09_K},
        log2_W_k5_N6401=math.log2(f9[(5, 6401)]["W"]),
        W_k5_N17=f9[(5, 17)]["W"], pN_k5_N17=f9[(5, 17)]["pN"],
        pN_k10_N6401=big["pN"], log2_inv_pN_k10_N6401=big["log2_inv_pN"],
        exponent_fraction_k10={str(N): f9[(10, N)]["log2_inv_pN"] / big["log2_inv_pN"] for N in (801, 1601, 3201)},
        copies_W_k5=copies_depth(3, 0.9), copies_W_k13=copies_depth(11, 0.9),
        theorem_W={str(k): th9[k]["W"] for k in (1, 2, 3, 5, 10, 13)},
        theorem_kappa={str(k): th9[k]["kappa"] for k in (1, 2, 5, 13)},
        slope_6401={str(r["q"]): r["slope_6401"] for r in D["rates"]},
        exact_W={f"n={r['n']},k={r['k']}": r["W"] for r in D["exact"]},
        exact_W_fixed_unitary={f"n={r['n']},k={r['k']}": r["W"] for r in D["exact_fixed_unitary"]},
        validation_cases=len(D["validation"]),
        validation_max_ratio=max(v["ratio"] for v in D["validation"]),
        validation_min_ratio=min(v["ratio"] for v in D["validation"]),
        validation_all_below=all(v["true_error"] <= v["bound"] * (1 + 1e-9) for v in D["validation"]),
    )


def report(D, Q):
    print("\nRates per fresh qubit (bits): q, copies alpha/ln2, lower Lambda(q^2), upper q^2/(1-q^2)^2, ratio, "
          "2^Lambda, slope of log2(1/p_N) at N=6401 (k = 7 to 10)")
    for r in D["rates"]:
        print(f"  q={r['q']}: {r['copies']:.4f}  {r['lower']:.4f}  {r['upper']:.4f}  {r['ratio']:.3f}  "
              f"{r['factor_lower']:.4g}  {r['slope_6401']:.3f}")
    print("\nq=0.9 worst-case chain: p_N and W >= ceil((1-eps)/(2 p_N)) - 1")
    f9 = {(r["k"], r["N"]): r for r in D["finite_q09"]}
    for k in Q09_K:
        print(f"  k={k:2d}: " + "  ".join(f"N={N}:{f9[(k, N)]['pN']:.4g}" for N in (7, 11, 17, 101, 801, 6401))
              + f"  | W(6401) >= {f9[(k, 6401)]['W']:.4g}")
    print("\nTheorem S7, q=0.9 (k, y_k, kappa, kappa/ln2, W):")
    for t in D["theorem"]["0.9"][:13]:
        print(f"  k={t['k']:2d}  y_k={t['y_k']:.4f}  kappa={t['kappa']:.4f}  kappa/ln2={t['kappa_bits']:.3f}  W>={t['W']:.4g}")
    print("\nValidation (q, k, N, true error probability, bound p_N, bound/true):")
    for v in D["validation"]:
        print(f"  {v['q']}  {v['k']}  {v['N']:2d}  {v['true_error']:.4e}  {v['bound']:.4e}  {v['ratio']:6.2f}")
    print("\nExact echo states of all qubits, q=0.9, eps=0.01:")
    for r in D["exact"] + D["exact_fixed_unitary"]:
        print(f"  n={r['n']:2d} k={r['k']} N={r['N']}: W >= {r['W']}, distance after storing {r['distance_after_storing']:.4f}"
              + ("  (one fixed unitary)" if r["fixed_unitary"] else ""))
    print("\nQUOTED NUMBERS")
    for key, val in Q.items():
        print(f"  {key}: {val}")


# ============================================================================== --check (reproduce_paper.py)
def check(workers=4):
    """Recompute the quoted numbers and the small validation rows; compare with collective_memory.json."""
    D = json.loads(OUT.read_text())
    f9 = {(r["k"], r["N"]): r for r in D["finite_q09"]}
    fails = []

    def close(a, b, rtol, what):
        if not math.isclose(a, b, rel_tol=rtol):
            fails.append(f"{what}: recomputed {a!r} vs stored {b!r}")

    jobs = [(6401, k, 0.9) for k in (1, 5, 7, 10)] + [(N, 10, 0.9) for N in (3201, 1601, 801)]
    jobs += [(N, k, 0.9) for N in (17, 11, 7) for k in (1, 2, 3, 5)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for (N, k, _q), row in zip(jobs, pool.map(chain_row, jobs)):
            close(row["pN"], f9[(k, N)]["pN"], 1e-9, f"p_N(k={k}, N={N})")
        small = [v for v in D["validation"] if v["N"] <= 13]
        for v, row in zip(small, pool.map(validation_row, [(v["q"], v["k"], v["N"]) for v in small])):
            close(row["true_error"], v["true_error"], 1e-8, f"true error (q={v['q']}, k={v['k']}, N={v['N']})")
        stored = D["exact"] + D["exact_fixed_unitary"]
        for old, new in zip(stored, pool.map(exact_row, [(r["N"], r["k"], r["q"], EPS, r["fixed_unitary"]) for r in stored])):
            if old["W"] != new["W"]:
                fails.append(f"exact depth: recomputed {new} vs stored {old}")
    for t in D["theorem"]["0.9"][:13]:
        if theorem_bound(t["k"], 0.9)["W"] != t["W"]:
            fails.append(f"Theorem S7 k={t['k']}")
    Q = quoted(D)
    assert Q == json.loads(json.dumps(D["quoted"])), "stored quoted numbers differ from the data"
    # Letter and Sec. V: registers of 6401 and 17 qubits, exact small reservoirs, saturation, slope
    W = Q["W_N6401"]
    assert W["1"] == 915 and 1.0e6 <= W["2"] < 1.1e6 and 1.8e15 <= W["5"] < 1.9e15 and 2.8e30 <= W["10"] < 2.9e30, W
    assert 50 <= Q["log2_W_k5_N6401"] < 51, Q
    assert 5.7e5 <= Q["W_k5_N17"] < 5.8e5 and round(Q["copies_W_k5"]) == 308, Q
    assert 5.7e28 <= math.ceil(0.02 / (2 * Q["pN_k10_N6401"])) - 1 < 5.8e28                   # at eps = 0.98
    assert Q["exact_W"] == {"n=4,k=1": 166, "n=6,k=1": 357, "n=8,k=1": 680, "n=10,k=1": 955, "n=5,k=2": 315,
                            "n=7,k=2": 928, "n=9,k=2": 2804, "n=6,k=3": 315, "n=8,k=3": 1681}, Q["exact_W"]
    assert Q["exact_W_fixed_unitary"] == {"n=5,k=2": 302, "n=7,k=2": 909, "n=9,k=2": 2754}, Q["exact_W_fixed_unitary"]
    for r in D["exact"]:                                                                       # the bounds of Proposition S8 hold
        assert depth_from_error(true_error(r["N"], r["k"], r["q"])["error"]) <= r["W"], r
    fr = Q["exponent_fraction_k10"]
    assert (round(fr["801"], 3), round(fr["1601"], 3), round(fr["3201"], 3)) == (0.897, 0.948, 0.981), fr
    assert abs(Q["slope_6401"]["0.9"] - 10.05) < 0.01, Q["slope_6401"]
    assert Q["validation_all_below"] and Q["validation_cases"] == 54, "true error probability above the bound"
    assert all(r["converged"] and r["monotone"] for r in D["finite_q09"] + sum(D["finite_6401"].values(), [])), "chain did not converge"
    assert all(v["converged"] for v in D["validation"]), "validation did not converge"
    # finite registers exceed Theorem S7 at q = 0.9 and N = 6401 and never exceed the one-step ceiling (nor Theorem S4, see exact_rate.py)
    for t in D["theorem"]["0.9"][:10]:
        assert t["W"] <= W[str(t["k"])], t
    for r in D["finite_q09"] + sum(D["finite_6401"].values(), []):
        assert r["W"] <= 0 or math.log10(r["W"]) <= upper_bound_log10W(r["k"], r["q"]), r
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
