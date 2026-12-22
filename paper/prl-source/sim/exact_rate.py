#!/usr/bin/env python3
"""The exact rate (Theorem 1): rate function, explicit upper bound (log2_ceiling) at finite k, size limit, information law, and the
numbers that the Letter and the Supplemental Material quote about them.

    python3 exact_rate.py            writes exact_rate.json (read by figures/fig3a.py and figS1.py) and prints the numbers
    python3 exact_rate.py --check    recomputes everything, compares it with exact_rate.json, asserts the text

Notation: r = q^2, nu = 1 - q, eps = accuracy, k = fresh qubits per time step.
  rate        Lambda(r) = sum_j r^j/(1 - r^j)                     bits per fresh qubit
  ceiling     W <= m ceil(2^E ln(1/eps)),  E = 1/eta + k Lambda_{m,eta} + a_m log2(P/eps),
              Lambda_{m,eta} = sum_{j<=m} r^j/(1-eta-r^j), a_m = 2 r^m/(1-eta-r^m), log2 P = k r/(1-r);
              every m >= 1 and 0 < eta < 1-r is allowed, and log2_ceiling minimizes over both
  lower bound W >= (1-eps)/2 exp(kappa_k Lambda(r)) - 1, kappa_k = y_k^2/2, PhiBar(y_k) = 2^-(k+1)
  size        W <= ceil(nu^-(n-k) ln(1/eps)): n - k qubits are retained from one time step to the next
  information k r/(1-r) bits about the whole input history; a shift register holds sum_j [1 - h2((1+q^j)/2)] per k
Precision: NumPy float64 in the log domain; no randomness.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import log_ndtr

HERE = Path(__file__).resolve().parent
OUT = HERE / "exact_rate.json"
EPS = 0.01


def powers(x):
    n = int(math.ceil(math.log(1e-18 * (1 - x)) / math.log(x))) + 1
    return x ** np.arange(1, n + 1)


def rate(q):
    y = powers(q * q)
    return float(np.sum(y / (1 - y)))


def rate_curvature(q):
    """S(r) = sum_j r^j/(1-r^j)^2, which sets the O(sqrt k) correction 2 sqrt(2 k S)."""
    y = powers(q * q)
    return float(np.sum(y / (1 - y) ** 2))


def one_step_rate(q):
    return q * q / (1 - q * q) ** 2


def copies_rate(q):
    return 0.5 * math.log2(1 / (1 - q * q))


def exponent(k, q, eps, m, eta):
    r = q * q
    y = r ** np.arange(1, m + 1)
    a = 2 * y[-1] / (1 - eta - y[-1])
    return 1 / eta + k * float(np.sum(y / (1 - eta - y))) + a * (k * r / (1 - r) + math.log2(1 / eps))


def log2_ceiling(k, q, eps=EPS):
    """min over m, eta of log2 of m ceil(2^E ln(1/eps)); returns (log2 W, m, eta)."""
    r = q * q
    mmax = int(math.ceil(math.log(1e7 * k / (1 - r)) / -math.log(r))) + 2
    best = (math.inf, 0, 0.0)
    for m in np.unique(np.geomspace(1, mmax, 80).astype(int)):
        f = lambda t: exponent(k, q, eps, int(m), math.exp(t))
        s = minimize_scalar(f, bounds=(math.log(1e-6 * (1 - r)), math.log((1 - r) * (1 - 1e-9))), method="bounded",
                            options={"xatol": 1e-10})
        L = s.fun + math.log2(math.log(1 / eps))
        L = math.log2(m) + (math.log2(math.ceil(2 ** L)) if L < 40 else L)
        if L < best[0]:
            best = (float(L), int(m), float(math.exp(s.x)))
    return best


def kappa(k):
    """kappa_k = y_k^2/2 with PhiBar(y_k) = 2^-(k+1), solved in the log domain."""
    t = -(k + 1) * math.log(2)
    y = brentq(lambda y: log_ndtr(-y) - t, 0, math.sqrt(-2 * t) + 1, xtol=1e-13)
    return y * y / 2


def log2_lower(k, q, eps=EPS):
    """log2 of (1-eps)/2 exp(kappa_k Lambda) - 1, or None if this is not positive."""
    e = kappa(k) * rate(q) / math.log(2) + math.log2((1 - eps) / 2)
    return e if e > 50 else (math.log2(2 ** e - 1) if e > 0 else None)


# Table S1, for each q at k = 1, 2, 5, 10, 100: upper bound, leading term, lower bound, registers of 6401 qubits
TABLE_S1 = {
    "0.5": ((7.5, 8.4, 10.9, 14.3, 62.5), (0.4, 0.8, 2.1, 4.2, 42.1), (None, None, None, 1.9, 39.4), (0.0, 1.0, 3.0, 5.6, None)),
    "0.9": ((33.5, 48.8, 89.7, 153, 1168), (10.4, 20.8, 51.9, 104, 1038), (2.0, 8.8, 33.7, 80.3, 996), (9.8, 20.0, 50.7, 101, None)),
    "0.99": ((402, 678, 1452, 2686, 23655), (223, 447, 1117, 2233, 22334), (72.2, 212, 746, 1750, 21469), (171, 349, None, None, None))}


def log2_size(retained, q, eps=EPS):
    """log2 of the size limit nu^-(n-k) ln(1/eps), without the ceiling; retained = n - k."""
    return retained * math.log2(1 / (1 - q)) + math.log2(math.log(1 / eps))


def h2(p):
    return 0.0 if p in (0.0, 1.0) else -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def shift_register(q):
    s, j = 0.0, 1
    while q ** (2 * j) > 1e-17:
        x = q ** j
        s += (x * x / 2 + x ** 4 / 12 + x ** 6 / 30) / math.log(2) if x < 1e-2 else 1 - h2((1 + x) / 2)
        j += 1
    return s


def log2_gate_ceiling(k, nu, eps=EPS):
    """Refined ceiling for one layer of two-qubit gates per step: backward step j costs at most
    min{k r^j/(1-eta-r^j), 2k log2(1/nu)} bits (Proposition S13), optimized over eta at large m."""
    r = (1 - nu) ** 2
    m = int(math.ceil(math.log(1e6 * k / nu) / -math.log(r)))
    y = r ** np.arange(1, m + 1)

    def f(t):
        eta = math.exp(t)
        a = 2 * y[-1] / (1 - eta - y[-1])
        return (1 / eta + float(np.sum(np.minimum(k * y / (1 - eta - y), 2 * k * math.log2(1 / nu))))
                + a * (k * r / (1 - r) + math.log2(1 / eps)))
    s = minimize_scalar(f, bounds=(math.log(1e-4 * (1 - r)), math.log((1 - r) * (1 - 1e-9))), method="bounded")
    return s.fun + math.log2(m * math.log(1 / eps))


def copies_depth_exact(r, q, eps):
    """Exact memory depth of repaired copies (k = r + 2) for histories that differ in the last stored bit: the smallest
    number L of blank steps after which the full states, old and new copies, are within trace distance eps.  This pair
    is the extreme one, because after a vote the state depends on the past only through the distribution of one bit."""
    p = (1 - q) / 2
    x = [[(s >> i) & 1 for i in range(r)] for s in range(1 << r)]
    noise = np.array([[p ** sum(a != b for a, b in zip(u, v)) * (1 - p) ** sum(a == b for a, b in zip(u, v))
                       for v in x] for u in x])
    vote = noise[[0 if sum(u) < r / 2 else -1 for u in x]]              # law of the new copies for each old string
    diff, L = noise[0] - noise[-1], 0                                   # difference of the laws of the copies after storing
    while True:
        L += 1
        if 0.5 * np.abs(np.einsum("i,ij,il->jl", diff, noise, vote)).sum() <= eps:
            return L
        diff = diff @ vote


def fading_counterexample(q=0.9, r=3, tmax=100):
    """Repaired copies against Theorem 3 of Xiong et al., arXiv:2505.10080v3:
    Delta O <= ||O|| sqrt(2 ln 2 q^(b(t-1))) [S2(rho_a||sigma_a) + S2(rho_h||sigma_h)]^(1/2), b = 1/ln 2, S2 in bits.
    Hidden states: r copies of diag(1-p, p) and of diag(p, 1-p), p = (1-q)/2; the same blank input at every step;
    O = Z on one memory qubit.  Delta O from the exact Markov chain on the 2^r memory strings."""
    p = (1 - q) / 2
    S = 1 << r
    bits = np.array([[(x >> i) & 1 for i in range(r)] for x in range(S)])
    rho = np.prod(np.where(bits == 0, 1 - p, p), 1)
    sig = np.prod(np.where(bits == 0, p, 1 - p), 1)
    s2 = math.log2(float(np.sum(rho ** 2 / sig)))
    maj = (bits.sum(1) > r // 2).astype(int)
    out = {0: rho, 1: sig}                             # state after a vote for 0 or 1 and one layer of noise
    z = 1 - 2 * bits[:, 0]
    rows, first = [], None
    for t in range(1, tmax + 1):
        rho = sum(rho[maj == b].sum() * out[b] for b in (0, 1))
        sig = sum(sig[maj == b].sum() * out[b] for b in (0, 1))
        d = abs(float(z @ (rho - sig)))
        bound = math.sqrt(2 * math.log(2) * q ** ((t - 1) / math.log(2)) * s2)
        rows.append((t, d, bound))
        first = t if first is None and d > bound else first
    return dict(q=q, copies=r, k=r + 2, n=2 * r + 2, S2_bits=s2, first_violation=first,
                t=[a[0] for a in rows], difference=[a[1] for a in rows], claimed_bound=[a[2] for a in rows])


def compute():
    D = dict(meta=dict(script="paper/prl-source/sim/exact_rate.py", eps=EPS, precision="float64", randomness="none"))
    D["rates"] = [dict(q=q, rate=rate(q), copies=copies_rate(q), one_step=one_step_rate(q), S=rate_curvature(q),
                       shift=shift_register(q), cap=q * q / (1 - q * q), size_per_k=rate(q) / math.log2(1 / (1 - q)))
                  for q in (0.3, 0.5, 0.7, 0.9, 0.95, 0.99, 0.999)]
    nus = np.geomspace(1e-3, 0.7, 60)
    D["rate_curve"] = dict(nu=nus.tolist(), rate=[rate(1 - x) for x in nus], copies=[copies_rate(1 - x) for x in nus])
    ks = sorted(set(list(range(1, 17)) + [int(round(x)) for x in np.geomspace(16, 1e6, 60)]))
    D["bounds"] = {}
    for q in (0.5, 0.9, 0.99):
        up = [log2_ceiling(k, q) for k in ks]
        D["bounds"][str(q)] = dict(k=ks, log2_ceiling=[u[0] for u in up], m=[u[1] for u in up], eta=[u[2] for u in up],
                                   log2_lower=[log2_lower(k, q) for k in ks])
    D["gates"] = [dict(nu=nu, ceiling_per_k_nu=log2_gate_ceiling(1000, nu) * nu / 1000,
                       perfect_gate_rate_nu=rate(1 - nu) * nu) for nu in (1e-2, 1e-3, 1e-4, 1e-5)]
    D["counterexample"] = fading_counterexample()
    D["inputs_per_bit_q09"] = (1 - h2(0.01)) * (1 - 0.81) / 0.81
    return D


def report(D):
    for t in D["rates"]:
        print("q={q}: rate {rate:.4g}, copies {copies:.3g}, one step {one_step:.4g}, S {S:.4g}, shift/cap "
              "{shift:.3f}/{cap:.3f}, necessary size n/k {size_per_k:.3g}".format(**t), " ratio %.3f" % (t["shift"] / t["cap"]))
    for q, b in D["bounds"].items():
        print("q =", q, {k: (round(u, 1), None if l is None else round(l, 1))
                         for k, u, l in zip(b["k"], b["log2_ceiling"], b["log2_lower"]) if k in (1, 2, 3, 4, 5, 8, 10, 13, 16)},
              "k = 1e6: %.3f / %.3f bits per qubit" % (b["log2_ceiling"][-1] / 1e6, b["log2_lower"][-1] / 1e6))
    print("gate ceiling x nu/k:", [(g["nu"], round(g["ceiling_per_k_nu"], 2), round(g["perfect_gate_rate_nu"], 2)) for g in D["gates"]])
    c = D["counterexample"]
    print("counterexample: S2 = %.2f bits, first violation t = %d, t = 100: %.3f versus claimed bound %.4f"
          % (c["S2_bits"], c["first_violation"], c["difference"][99], c["claimed_bound"][99]))
    print("k needed for 100 binary inputs at 1%% error, q = 0.9: %.2f" % (100 * D["inputs_per_bit_q09"]))


def quoted(D):
    """Asserts the numbers that the Letter and the Supplemental Material quote and that no other check covers."""
    t = {x["q"]: x for x in D["rates"]}
    b = {q: {k: (u, l) for k, u, l in zip(v["k"], v["log2_ceiling"], v["log2_lower"])} for q, v in D["bounds"].items()}
    near = lambda a, x, digits: round(a, digits) == x or (_ for _ in ()).throw(AssertionError((a, x)))
    # Theorem 1: rate, factor per fresh qubit, rates of repaired copies, small k
    near(t[0.9]["rate"], 10.38, 2), near(2 ** t[0.9]["rate"] / 100, 13.3, 1), near(t[0.99]["rate"], 223, 0)
    near(t[0.9]["copies"], 1.2, 1), near(t[0.99]["copies"], 2.8, 1)
    near(t[0.9]["copies"] / t[0.9]["rate"], 0.12, 2), near(t[0.99]["copies"] / t[0.99]["rate"], 0.013, 3)
    # Theorem 2 in bits, 2.5e-5/ln 2 (Supplemental Sec. XI); unequal Pauli errors: the two rates agree only for p_X = p_Y
    near(2.5 / math.log(2), 3.6, 1)
    assert rate(1 - 2 * (0.01 + 0.01)) == rate(1 - 4 * 0.01) and rate(1 - 2 * (0.01 + 0.02)) < rate(1 - 4 * 0.01)
    # rare refreshing (Sec. IX): k qubits every P steps, W <= P (W' + 2) with the bound W' of Theorem S4 for q^P
    rare = lambda k, q, P: P * (2 ** log2_ceiling(k, q ** P)[0] + 2)
    assert rare(23, 0.99, 100) < 1e6 < rare(24, 0.99, 100)                                   # Letter: "takes k >= 24"
    for q in (0.5, 0.9, 0.99):                                                               # same average supply: steady is best
        assert all(P * rate(q ** P) < rate(q) for P in range(2, 30)), q
    # retained qubits per reinitialized qubit (Letter, introduction); size against the upper bounds in the caption of Fig. 3
    per_k = lambda q: rate(q) / math.log2(1 / (1 - q))
    near(per_k(0.9), 3.1, 1), near(per_k(0.99), 34, 0)
    for n, k in ((36, 2), (100, 2), (36, 5)):
        assert log2_size(n - k, 0.9) > log2_ceiling(k, 0.9)[0], (n, k)
    for n, k in ((36, 2), (36, 5)):                                       # A and C at q = 0.99: below the guaranteed memory
        assert log2_size(n - k, 0.99) < log2_lower(k, 0.99) or log2_size(n - k, 0.99) < 349, (n, k)
    # Table S1: upper bounds rounded up, lower bounds rounded down; last row: registers of 6401 qubits
    registers = {q: {r["k"]: r for r in rows} for q, rows in json.load(open(HERE / "collective_memory.json"))["finite_6401"].items()}
    up_, down = (lambda a, d: math.ceil(a * 10 ** d) / 10 ** d), (lambda a, d: math.floor(a * 10 ** d) / 10 ** d)
    for q, row in TABLE_S1.items():
        for k, up, lead, low, reg in zip((1, 2, 5, 10, 100), *row):
            u, l, r = log2_ceiling(k, float(q))[0], log2_lower(k, float(q)), registers[q].get(k)
            assert up_(u, 1 if up < 100 else 0) == up, (q, k, u, up)
            near(k * rate(float(q)), lead, 1 if lead < 100 else 0)
            assert l is None or l < 0 if low is None else down(l, 1 if low < 100 else 0) == low, (q, k, l, low)
            assert r is None if reg is None else down(math.log2(r["W"]), 1 if reg < 100 else 0) == reg, (q, k, r, reg)
    near(log2_ceiling(100, 0.9)[0] / 100, 11.7, 1), near(log2_ceiling(1000, 0.9)[0] / 1000, 10.8, 1)
    near(b["0.9"][1000000][0] / 1e6, 10.39, 2)
    # size: retained qubits needed for the rate, 8 retained qubits, one idle qubit
    near(t[0.9]["size_per_k"], 3.1, 1), near(math.log(2) / 2, 0.35, 2)    # limit at weak noise
    assert 4.6e8 < 2 ** log2_size(8, 0.9) <= 4.7e8
    assert math.ceil(2 ** log2_size(1, 0.9)) == 47 and 1 + max(l for l in range(200) if 0.9 ** (l + 1) > EPS) == 43
    # where size is the limit: at q = 0.99 and k = 2, Eq. (4) stays below 6401 register qubits exactly for n <= 54
    guaranteed = math.log2(registers["0.99"][2]["W"])
    assert [n for n in range(3, 200) if log2_size(n - 2, 0.99) < guaranteed] == list(range(3, 55)), guaranteed
    # first term of the rate, proved by Senge (arXiv:2612.01141), and the slopes of the exact finite-size values there (nats)
    near(0.81 / 0.19 / t[0.9]["rate"], 0.41, 2), near(5.479 / math.log(2), 7.9, 1), near(6.933 / math.log(2), 10.0, 1)
    # a bit stored repeatedly, 100 steps later, at k = 2: error at most (L + 1) p with W >= (1 - eps)/(2p) - 1, against 1% in the task of Fig. 2(a)
    assert 101 * (1 - EPS) / 2 / registers["0.9"][2]["W"] < 5e-5 and 101 * (1 - EPS) / 2 / registers["0.9"][1]["W"] > 0.01
    # information
    near(t[0.9]["cap"], 4.26, 2), near(2 * t[0.9]["cap"], 8.5, 1), near(1 - h2(0.01), 0.919, 3), near(100 * D["inputs_per_bit_q09"], 21.6, 1)
    near(t[0.9]["shift"] / t[0.9]["cap"], 0.80, 2)
    assert t[0.9]["shift"] / t[0.9]["cap"] >= 0.79                                            # Letter: "at least 79%"
    near(shift_register(1e-3) / 1e-6, 0.72, 2), near(t[0.999]["shift"] / t[0.999]["cap"], 0.81, 2)
    # linear capacity of the shift register for one copy, sum_j q^(2j) per input qubit, relative to 2 ln 2 q^2/(1-q^2)
    near(sum(0.9 ** (2 * j) for j in range(1, 400)) / (2 * math.log(2) * t[0.9]["cap"]), 0.72, 2)
    # repaired copies: memory depth at k = 5 and 15, copies without a vote
    flip = lambda n, p: sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(n // 2 + 1, n + 1))
    # Letter: registers of 6401 qubits reach at least 94% of the leading term for every k from 1 to 13
    assert all(math.log2(registers["0.9"][k]["W"]) >= 0.94 * k * t[0.9]["rate"] for k in range(1, 14))
    assert 9.8 <= math.log2(registers["0.9"][1]["W"]) < b["0.9"][1][0] < 33.6
    assert math.ceil(math.log(0.9 / EPS) / -math.log1p(-2 * flip(3, 0.05))) == 309    # Eq. (S10), one copy
    assert copies_depth_exact(3, 0.9, EPS) == 316                                            # all qubits read out
    deep = math.log(0.9 / EPS) / -math.log1p(-2 * flip(13, 0.05))
    assert 2e6 < deep < 2.3e6, deep                                                           # k = 15: "two million"
    unrepaired = lambda L: 0.5 * sum(math.comb(13, j) * abs(x ** j * y ** (13 - j) - y ** j * x ** (13 - j))
                                     for x, y in [((1 + 0.9 ** L) / 2, (1 - 0.9 ** L) / 2)] for j in range(14))
    assert next(L for L in range(1, 200) if unrepaired(L + 1) <= EPS) == 53, "copies without a vote"
    # 1% amplitude damping on 100 qubits (Sec. IX); rate at 1 - q = 0.004 and the constant of Theorem 2 there (Sec. VI)
    near(100 * math.log2(1.01), 1.4, 1), near(rate(0.996), 674, 0), near(2.5e-5 / math.log(2) / 0.004, 0.009, 3)


def check():
    D, F = compute(), json.load(open(OUT))

    def same(a, b, path=""):
        if isinstance(a, dict):
            assert set(map(str, a)) == set(b), path
            for k in a:
                same(a[k], b[str(k)], f"{path}/{k}")
        elif isinstance(a, (list, tuple)):
            assert len(a) == len(b), path
            for i, (x, y) in enumerate(zip(a, b)):
                same(x, y, f"{path}/{i}")
        elif isinstance(a, float) and b is not None and math.isfinite(a):
            assert abs(a - b) <= 1e-6 * max(1, abs(b)), (path, a, b)
        else:
            assert a == b or (isinstance(a, float) and not math.isfinite(a)), (path, a, b)
    same(D, F)
    quoted(D)
    b = {q: dict(zip(v["k"], v["log2_ceiling"])) for q, v in D["bounds"].items()}
    for q, v in D["bounds"].items():                     # both bounds approach the same rate, from either side
        R = rate(float(q))
        S = rate_curvature(float(q))
        for k, u, l in zip(v["k"], v["log2_ceiling"], v["log2_lower"]):
            assert u >= k * R and (l is None or l <= k * R), (q, k)
            if k >= 1000:
                assert u - k * R <= 2 * math.sqrt(2 * k * S) + 40 and k * R - l <= R * (1 + math.log2(k)), (q, k)
    # no register of the algorithmic-cooling reservoir and no noisy-gate run lies above a bound
    C = json.load(open(HERE / "collective_memory.json"))
    for q, rows in list(C["finite_6401"].items()) + [("0.9", C["finite_q09"])]:
        for x in rows:
            if x["k"] <= 16 and x["W"] > 0:
                w = math.log2(x["W"])
                assert w <= log2_size(x["N"], float(q)), x
                if q in b:
                    assert w <= b[q][x["k"]], x
    G = json.load(open(HERE / "noisy_gates.json"))
    for x in G["runs"]:
        if x["W"]:
            assert math.log2(x["W"]) <= min(log2_gate_ceiling(x["k"], x["nu"]), log2_size(x["n"] - x["k"], 1 - x["nu"])), x
    c = D["counterexample"]
    assert c["first_violation"] == 15 and round(c["difference"][99], 2) == 0.42 and c["claimed_bound"][99] < 0.0023
    print("exact rate: stored numbers reproduced; quoted numbers asserted; ceilings, size limit and lower bounds are consistent with all "
          "register and noisy-gate data")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    if ap.parse_args().check:
        check()
    else:
        data = compute()
        json.dump(data, open(OUT, "w"), indent=1)
        report(data)
