"""Independent numerical checks of the constants of manuscript v2 (Theorem 1 and Supplemental Sec. III H).

Run from paper/prl-source/checks:  python3 verify_rates.py
scripts/reproduce_paper.py runs this file with runpy and asserts on the dict d["worst"] (worst-case margins over
the grids below) and on d["values"] (numbers quoted in the text).  Numeric precision: NumPy float64 (log domain
where 2^-f would underflow), mpmath 30 digits for the Gaussian tails, scipy.optimize for the brute-force
minimization.  No randomness.  These are numerical checks of stated steps, not proofs.

Checks:
  1. the closed-form optimum (1+sqrt Gamma)^2/(1-q^2) of the ceiling equals a brute-force minimization over the
     Schatten index s in (1,2] and 0 < eta < 1-q^2 (relative difference), q grid x k = 1..60;
  2. the optimized ceiling never exceeds the bound of the first version, (1+4q)/(1-q) + beta_q k, which is the
     general form at s = 2, eta = 1 - q;
  3. delta^-1 <= 2^(k/(1-q)^2) for k >= 4 (the simple form kept in Fig. 3a);
  4. log2 delta^-1 - k q^2/(1-q^2)^2 = O(sqrt k), with the limit 2q(1 + sqrt2 q^2)/(1-q^2)^(3/2) of the ratio;
  5. the two conditions of the contraction proof, (a+1) delta <= 1 and 2^-(1-theta) <= 1 - delta, on a grid of
     q, s, eta and budgets b = 0..60, with theta = s q^2/(1+q^2(s-1)), a = s q^2/((s-1)(1-q^2-eta)),
     c = 2^(-1/eta), P_* = 2^((s-1) q^2 b/(1-q^2)), delta = c (4 2^(b(s-1)/s) P_*)^-a, and that this delta is the
     general form of the ceiling;
  6. the sharpened compression inequality T(y)^2 - y^2 >= T(0)^2 (PhiBar(T(y)) = 2^-k' PhiBar(y)), k' = 1..20,
     y in [0, 12], and the concavity of u -> -ln PhiBar(sqrt u) behind it;
  7. the slow-descent identity 2A_j q^2/(1 + 2A_j (1-q^2)) = 2A_{j+1}, 2A_j = x^(j+1)/(1-x^(j+1)), x = q^2, and
     sum_j 2A_j = Lambda(x);
  8. the rates of Supplemental Sec. III H, lower <= upper for all q, and their agreement to order q^4 (difference ~ q^6);
  9. the echo-state cap k q^2/(1-q^2), the information cap k q^2/((1-q^2)(1-h2(eps))), the explicit ceiling at
     q = 0.9, k = 5, and the half-lives ln 2/-ln(1-2p_r) of repaired copies at a flip probability of 1% per step.
"""
import math

import numpy as np
import mpmath as mpm
from scipy.optimize import minimize_scalar


def closed(k, q):
    x = q * q
    s = 1 - x
    if k * x >= 2 * s:
        B = x * (k / s + 2 + 2 * q * math.sqrt(2 * k / s))
    else:
        B = x * (4 + k * (1 + x) / s)
    return (1 + math.sqrt(B)) ** 2 / s


def general(k, q, s, eta):
    x = q * q
    return 1 / eta + x / (1 - x - eta) * (2 * s / (s - 1) + k * (1 + x * (s - 1)) / (1 - x))


def v1(k, q):
    beta = q * (1 + q * q) / ((1 - q) * (1 - q * q))
    return (1 + 4 * q) / (1 - q) + beta * k


def brute(k, q):
    """min over s in (1, 2], eta in (0, 1-q^2) by nested bounded Brent searches (no use of the closed form)."""
    x = q * q

    def inner(s):
        r = minimize_scalar(lambda e: general(k, q, s, e), bounds=(1e-12, (1 - x) * (1 - 1e-12)), method="bounded",
                            options=dict(xatol=1e-13 * (1 - x), maxiter=500))
        return r.fun
    r = minimize_scalar(inner, bounds=(1 + 1e-9, 2.0), method="bounded", options=dict(xatol=1e-12, maxiter=500))
    return min(r.fun, inner(2.0))         # the optimum may sit on the boundary s = 2


worst = {}
values = {}

# ---------------------------------------------------------------------------------------- 1-4: the ceiling
QG = [0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.93, 0.95, 0.97, 0.99]
rel = 0.0
for q in QG:
    for k in range(1, 61):
        rel = max(rel, abs(brute(k, q) / closed(k, q) - 1))
worst["opt_rel"] = rel

qf = np.concatenate([np.linspace(1e-3, 0.999, 2000), [0.3, 0.5, 0.7, 0.9]])
v1_excess, v1_identity, simple4 = -np.inf, 0.0, np.inf
for q in qf:
    for k in list(range(0, 101)) + [200, 500, 1000, 10000]:
        L = closed(k, q)
        v1_excess = max(v1_excess, L - v1(k, q))
        v1_identity = max(v1_identity, abs(general(k, q, 2.0, 1 - q) - v1(k, q)) / v1(k, q))
        if k >= 4:
            simple4 = min(simple4, k / (1 - q) ** 2 - L)
worst["v1_excess"] = float(v1_excess)          # <= 0: the new ceiling is never looser
worst["v1_identity"] = float(v1_identity)      # s = 2, eta = 1 - q reproduces the first version
worst["simple4"] = float(simple4)              # >= 0: delta^-1 <= 2^(k/(1-q)^2) for k >= 4

asym = 0.0
for q in (0.3, 0.5, 0.7, 0.9):
    C = 2 * q * (1 + math.sqrt(2) * q * q) / (1 - q * q) ** 1.5
    for k in (1e4, 1e6, 1e8, 1e10):
        diff = closed(k, q) - k * q * q / (1 - q * q) ** 2
        assert diff > 0
        asym = max(asym, abs(diff / math.sqrt(k) - C) * math.sqrt(k) / C)   # = O(1): the next order is O(1/sqrt k)
worst["asym_scaled"] = asym                    # bounded => log2 delta^-1 - k q^2/(1-q^2)^2 = C sqrt k + O(1)

# ---------------------------------------------------------------------------------------- 5: proof conditions
mono, contraction, gen_identity = -np.inf, np.inf, 0.0
for q in np.concatenate([np.linspace(0.01, 0.99, 50), [0.999]]):
    x = q * q
    S = 1 + np.concatenate([np.logspace(-4, 0, 41)])                     # s in (1, 2]
    E = (1 - x) * np.concatenate([np.logspace(-4, -1e-4, 41)])           # eta in (0, 1 - q^2)
    s, eta = np.meshgrid(S, E, indexing="ij")
    theta = s * x / (1 + x * (s - 1))
    a = s * x / ((s - 1) * (1 - x - eta))
    for b in range(0, 61):
        log2_inv_delta = 1 / eta + a * (2 + b * (s - 1) / s + (s - 1) * x * b / (1 - x))   # -log2 of c(4 2^.. P_*)^-a
        gen_identity = max(gen_identity, float(np.max(np.abs(log2_inv_delta - general(b, q, s, eta))
                                                      / general(b, q, s, eta))))
        mono = max(mono, float(np.max(np.log2(a + 1) - log2_inv_delta)))                  # log2((a+1) delta) <= 0
        one_minus_delta = -np.expm1(-log2_inv_delta * math.log(2))
        contraction = min(contraction, float(np.min(one_minus_delta - 2.0 ** (-(1 - theta)))))
worst["general_identity"] = gen_identity
worst["mono_log2"] = mono                      # <= 0
worst["contraction"] = contraction             # >= 0

# ---------------------------------------------------------------------------------------- 6: compression
mpm.mp.dps = 30


def log_tail(z):
    return mpm.log(mpm.erfc(z / mpm.sqrt(2)) / 2)


def T(y, kp):
    target = log_tail(y) - kp * mpm.log(2)
    guess = mpm.sqrt(y * y + 2 * kp * mpm.log(2)) + 0.3
    return mpm.findroot(lambda z: log_tail(z) - target, guess)


comp, comp_gap = np.inf, {}
ys = [mpm.mpf(i) / 40 for i in range(0, 481)]                 # y in [0, 12], step 0.025
for kp in range(1, 21):
    T0 = T(mpm.mpf(0), kp)
    gmin = min(T(y, kp) ** 2 - y * y - T0 ** 2 for y in ys)
    comp = min(comp, float(gmin))
    comp_gap[kp] = float(T0 ** 2)
worst["compression"] = comp                    # >= 0 (equality at y = 0)
us = [mpm.mpf(i) / 20 for i in range(1, 2001)]                # u in (0, 100]
g = [-log_tail(mpm.sqrt(u)) for u in us]
worst["concavity"] = float(max(g[i + 1] - 2 * g[i] + g[i - 1] for i in range(1, len(g) - 1)))   # <= 0

# ---------------------------------------------------------------------------------------- 7: slow descent


def Lam(x, tol=1e-18):
    tot, m = 0.0, 1
    while True:
        t = x ** m / (1 - x ** m)
        tot += t
        if t < tol * tot:
            return tot
        m += 1


descent, lam_sum = 0.0, 0.0
for q in np.linspace(0.05, 0.99, 95):
    x = q * q
    A2 = [x ** (j + 1) / (1 - x ** (j + 1)) for j in range(0, 2000)]
    for j in range(0, 60):
        lhs = A2[j] * x / (1 + A2[j] * (1 - x))
        descent = max(descent, abs(lhs / A2[j + 1] - 1))
    lam_sum = max(lam_sum, abs(sum(A2) / Lam(x) - 1))
worst["descent"] = descent
worst["lambda_sum"] = lam_sum

# ------------------------------------------------------------------------------ 8: rates (Sec. III H)
table = []
for q in (0.3, 0.5, 0.7, 0.9):
    x = q * q
    table.append(dict(q=q, copies=0.5 * math.log2(1 / (1 - x)), lower=Lam(x), upper=x / (1 - x) ** 2,
                      ratio=x / (1 - x) ** 2 / Lam(x), factor_lower=2 ** Lam(x)))
values["table"] = table
qq = np.linspace(1e-3, 0.995, 3000)
worst["lower_le_upper"] = float(min(q * q / (1 - q * q) ** 2 - Lam(q * q) for q in qq))     # >= 0
worst["copies_le_lower"] = float(min(Lam(q * q) - 0.5 * math.log2(1 / (1 - q * q)) for q in qq))
values["q6_coefficient"] = [(q, (q * q / (1 - q * q) ** 2 - Lam(q * q)) / q ** 6) for q in (0.01, 0.05, 0.1)]

# ---------------------------------------------------------------------------------------- 9: quoted values
h2 = lambda e: -e * math.log2(e) - (1 - e) * math.log2(1 - e)
q, k, eps = 0.9, 5, 0.01
values["echo_cap_per_qubit"] = q * q / (1 - q * q)
values["info_cap_bits_k5"] = k * q * q / ((1 - q * q) * (1 - h2(eps)))
values["ceiling_log2_k5"] = closed(5, 0.9)
values["ceiling_leading_k5"] = 5 * 0.81 / 0.19 ** 2
values["ceiling_v1_log2_k5"] = v1(5, 0.9)
values["ceiling_W_log10_k5"] = closed(5, 0.9) * math.log10(2) + math.log10(math.log(1 / eps))


def p_r(r, p):
    return sum(math.comb(r, j) * p ** j * (1 - p) ** (r - j) for j in range(r // 2 + 1, r + 1))


values["half_lives_1pct"] = {r: math.log(2) / -math.log1p(-2 * p_r(r, 0.01)) for r in (1, 3, 5)}
values["compression_T0_squared"] = comp_gap

d = dict(worst=worst, values=values)
print("worst-case margins:")
for key, val in worst.items():
    print(f"  {key}: {val:.3e}")
print("Rates of Sec. III H (q, copies, lower Lambda, upper, upper/lower, 2^Lambda):")
for r in table:
    print(f"  {r['q']}: {r['copies']:.4f}  {r['lower']:.4f}  {r['upper']:.4f}  {r['ratio']:.3f}  {r['factor_lower']:.4g}")
print("(upper - lower)/q^6 as q -> 0:", [(a, round(b, 4)) for a, b in values["q6_coefficient"]])
print(f"echo-state cap per input qubit at q=0.9: {values['echo_cap_per_qubit']:.4f} bits")
print(f"information cap at q=0.9, k=5, eps=0.01: {values['info_cap_bits_k5']:.3f} bits")
print(f"ceiling at q=0.9, k=5: log2 delta^-1 = {values['ceiling_log2_k5']:.3f} (leading term "
      f"{values['ceiling_leading_k5']:.3f}; first version {values['ceiling_v1_log2_k5']:.3f}); "
      f"W <= 10^{values['ceiling_W_log10_k5']:.2f}")
print("half-lives at 1% flips per step (r: steps):", {r: round(v, 1) for r, v in values["half_lives_1pct"].items()})
