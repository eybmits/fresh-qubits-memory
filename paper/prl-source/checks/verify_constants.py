"""Deterministic checks of the closed formulas and constants in the proofs of the current manuscript.

Run from paper/prl-source/checks:  python3 verify_constants.py        (about ten seconds)
scripts/reproduce_paper.py runs this file with runpy and asserts on the dict d["worst"].  The operator inequalities
are tested on random instances by verify_inequalities.py, the bounds and quoted numbers by ../sim/exact_rate.py --check,
the finite registers by ../sim/collective_memory.py --check, and the constants of Theorem 2 by ../sim/noisy_gates.py
--check.  Precision: float64, mpmath with 30 digits for Gaussian tails.  No randomness.  These are numerical checks of
stated steps on grids, not proofs.

Entries of "worst" (">= 0" and "<= 0" up to rounding, "~ 0" relative error):
  closed_form   >= 0  Eq. (S8) minus the exponent of Eq. (S7) at the eta and m chosen in the proof
  minimized     >= 0  Eq. (S8) minus the exponent minimized over eta and m
  mono_law      >= 0  Lemma S8: distribution function of the new distance does not increase with a, by enumeration
  mono_cross    >= 0  Lemma S8: the crossing probability does not decrease with a
  mono_identity ~ 0   Lemma S8: displayed identity
  compression   >= 0  Lemma S10: T(y)^2 - y^2 - 2 kappa_k
  concavity     <= 0  Lemma S10: second differences of u -> -ln PhiBar(sqrt u)
  descent       ~ 0   Lemma S11: A_j q^2/(1 + 2 A_j s^2) = A_{j+1}
  gauss         ~ 0   Lemma S11: E exp[-A (q z + s g)^2]
  weak_noise    ~ 0   Lambda(e^{-t}) = [ln(1/t) + gamma]/t + 1/4 + O(t): largest |remainder|/t
  register_size  >= 0  Theorem S12: sqrt(N)/2 - Z, Z - 2.3, and a - t for every compression with z <= Z
  register_gain  >= 0  Theorem S12: z^2 - y^2 - 2 kappa for every compression with z <= Z, Eq. (S16)
  register_noise >= 0  Theorem S12: exponents of the bounds on E exp(-lambda y'), on the crossing probability, and on
                       E exp(-A_j y'^2) minus the exact ones, from the exact law of the noise
  register_bound >= 0  Theorem S12: log2 of the bound (S17) minus log2 p_{N,M} of the worst-case chain, M = 0..60
  shift_series  ~ 0   Eq. (S21): entropies versus series
  shift_ratio   >= 0  Sec. VII: increments of the ratio to the cap on a grid of q
  gate_sum      >= 0  Prop. S15: integral bound minus the sum
  gate_integral ~ 0   Prop. S15: value of the integral
"""
import math
import sys
from pathlib import Path

import mpmath as mpm
import numpy as np
from scipy.integrate import quad
from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
import collective_memory as cm  # noqa: E402
import exact_rate as er  # noqa: E402

worst, values = {}, {}


def low(name, x):
    worst[name] = min(worst.get(name, math.inf), float(x))


def high(name, x):
    worst[name] = max(worst.get(name, -math.inf), float(x))


# ----------------------------------------------------------------------------------- Theorem S4: the closed form
for q in (0.02, 0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.99, 0.995):
    r = q * q
    S, L = er.rate_curvature(q), er.rate(q)
    for b in (1, 1.5, 2, 3, 5, 8, 13, 30, 100, 1e3, 1e4, 1e6):
        for eps in (0.9, 0.5, 0.01, 1e-6, 1e-12):
            closed = b * L + 2 * math.sqrt(2 * S * b) + 2 / (1 - r) + 1 + math.log2(1 / eps) / b
            eta = min((1 - r) / 2, (2 * S * b) ** -0.5)
            m = math.ceil(math.log(4 * b / (1 - r) ** 2) / math.log(1 / r))
            low("closed_form", closed - er.exponent(b, q, eps, m, eta))
        low("minimized", b * L + 2 * math.sqrt(2 * S * b) + 2 / (1 - r) + 1 + math.log2(100) / b
            + math.log2(max(m, 1) + 1) + math.log2(math.log(100)) + 1 - er.log2_ceiling(b, q)[0])

# ----------------------------------------------------------------------------------- Lemma S8: monotone noise
for N in (3, 5, 7, 11, 15, 21):
    H = (N - 1) // 2
    for q in (0.05, 0.5, 0.9, 0.99):
        p = (1 - q) / 2
        pmf = lambda a, n1, n2: np.convolve(binom.pmf(np.arange(n1 + 1), n1, 1 - p), binom.pmf(np.arange(n2 + 1), n2, p))
        laws = [pmf(a, a, N - a) for a in range(H + 1)]                    # nu_a = Bin(a, 1-p) + Bin(N-a, p)
        dist = [np.array([law[w] + law[N - w] for w in range(H + 1)]) for law in laws]
        for a in range(H):
            c0, c1 = np.cumsum(dist[a]), np.cumsum(dist[a + 1])
            low("mono_law", (c0 - c1).min())                               # larger a: stochastically larger distance
            low("mono_cross", laws[a + 1][H + 1:].sum() - laws[a][H + 1:].sum())
            nu = pmf(a, a, N - 1 - a)
            for m in range(1, H + 1):
                lhs = c1[m - 1] - c0[m - 1]
                high("mono_identity", abs(lhs - (1 - 2 * p) * (nu[N - m] - nu[m - 1])))

# ----------------------------------------------------------------------------------- Lemmas S10 and S11
mpm.mp.dps = 30


def log_tail(z):
    return mpm.log(mpm.erfc(z / mpm.sqrt(2)) / 2)


for kp in (1, 2, 3, 5, 8, 13, 20):                                         # k = k' + 3
    y0 = mpm.findroot(lambda z: log_tail(z) + (kp + 1) * mpm.log(2), mpm.sqrt(2 * kp * mpm.log(2)) + 0.3)
    assert abs(float(y0 ** 2 / 2) / er.kappa(kp + 3) - 1) < 1e-10          # kappa_k = y_k^2/2, PhiBar(y_k) = 2^-(k-2)
    for i in range(0, 97):
        y = mpm.mpf(i) / 8
        T = mpm.findroot(lambda z: log_tail(z) - log_tail(y) + kp * mpm.log(2), mpm.sqrt(y * y + 2 * kp * mpm.log(2)) + 0.3)
        low("compression", T ** 2 - y ** 2 - y0 ** 2)
g = [-log_tail(mpm.sqrt(mpm.mpf(i) / 20)) for i in range(0, 2001)]
high("concavity", max(g[i + 1] - 2 * g[i] + g[i - 1] for i in range(1, 2000)))
for q in np.linspace(0.05, 0.99, 48):
    x, s2 = q * q, 1 - q * q
    A = [x ** (j + 1) / (1 - x ** (j + 1)) / 2 for j in range(61)]
    high("descent", max(abs(A[j] * x / (1 + 2 * A[j] * s2) / A[j + 1] - 1) for j in range(60)))
    for z in (0.0, 1.0, 3.0):
        a = A[0]
        top = -2 * a * math.sqrt(s2) * q * z / (1 + 2 * a * s2)            # maximum of the integrand
        num = quad(lambda t: math.exp(-a * (q * z + math.sqrt(s2) * t) ** 2 - t * t / 2) / math.sqrt(2 * math.pi),
                   top - 12, top + 12, points=[top], epsabs=0, epsrel=1e-12)[0]
        high("gauss", abs(num * math.sqrt(1 + 2 * a * s2) / math.exp(-a * x * z * z / (1 + 2 * a * s2)) - 1))
values["kappa_asymptotics"] = {k: er.kappa(k) - ((k - 2) * math.log(2) - 0.5 * math.log(4 * math.pi * (k - 2) * math.log(2)))
                               for k in (10, 100, 1000, 100000)}           # -> 0

# ----------------------------------------------------------------------------------- Theorem S12: register size
cases = 0
for q in (0.3, 0.5, 0.7, 0.9, 0.95):
    s2 = 1 - q * q
    for k in (4, 5, 8, 13, 30, 60):
        for N in (101, 401, 1601):
            if N < 16 * k / s2:
                continue
            cases += 1
            H, root = (N - 1) // 2, math.sqrt(N)
            aZ, Z, t, gain, epsN = cm.register_constants(N, k, q)
            low("register_size", min(root / 2 - Z, Z - 2.3))
            image = np.array(cm.worst_image(N, k - 3))
            y, z = (N - 2 * np.arange(H + 1)) / root, (N - 2 * image) / root
            low("register_size", (image[z <= Z] - t).min())
            low("register_gain", (z ** 2 - y ** 2 - gain)[z <= Z].min())
            a = np.unique(np.linspace(aZ, H, 40).astype(int))
            zz = (N - 2 * a) / root
            for f in np.linspace(0, 1, 21):                                # 0 <= lambda <= q z/s^2
                u = f * q * zz / s2
                exact = ((N - a) * np.log(np.cosh(u / root) - q * np.sinh(u / root))
                         + a * np.log(np.cosh(u / root) + q * np.sinh(u / root)))
                low("register_noise", (-q * u * zz + s2 * (1 + epsN) * u ** 2 / 2 - exact).min())
            A = [q ** (2 * j + 2) / (1 - q ** (2 * j + 2)) / (2 * (1 + epsN)) for j in range(13)]
            for a_, z_ in list(zip(a, zz))[::4]:
                law, signed = cm.disagreement_law(N, int(a_), (1 - q) / 2), (N - 2 * np.arange(N + 1)) / root
                if law[H + 1:].sum() > 0:
                    low("register_noise", -A[0] * z_ ** 2 - math.log(law[H + 1:].sum()))
                for j in range(12):
                    low("register_noise", -A[j + 1] * z_ ** 2 - math.log((law * np.exp(-A[j] * signed ** 2)).sum()))
tight = {}
for N, k, q in ((801, 30, 0.5), (1601, 60, 0.5), (1601, 30, 0.7), (1201, 13, 0.9)):
    bound, exact = cm.register_bounds(N, k, q, 60), np.log2(cm.crossing_probabilities(N, k - 3, q, 60))
    low("register_bound", (bound - exact).min())
    tight[(N, k, q)] = (round(-bound.min(), 1), round(-exact[-1], 1), round(k * er.rate(q), 1))
values["register"] = dict(cases=cases, bits_bound_exact_leading=tight)

# ----------------------------------------------------------------------------------- weak noise and Sec. VII
for t in (0.3, 0.1, 0.03, 0.01, 1e-3):
    high("weak_noise", abs(er.rate(math.exp(-t / 2)) - (math.log(1 / t) + np.euler_gamma) / t - 0.25) / t)
qs = np.concatenate([[0.01, 0.05], np.linspace(0.1, 0.99, 90), [0.995, 0.999]])
ratio = []
for q in qs:
    series, i = 0.0, 1
    while True:
        term = q ** (2 * i) / (1 - q ** (2 * i)) / (2 * i * (2 * i - 1))
        series += term
        if term < 1e-15 * series or i > 200000:
            break
        i += 1
    high("shift_series", abs(series / math.log(2) / er.shift_register(q) - 1))
    ratio.append(er.shift_register(q) * (1 - q * q) / (q * q))
low("shift_ratio", np.diff(ratio).min())
values["shift_ratio"] = dict(q=qs.tolist(), ratio=ratio, limits=[1 / (2 * math.log(2)), 2 - math.pi ** 2 / (12 * math.log(2))])

# ----------------------------------------------------------------------------------- Proposition S15
for nu in (0.1, 0.01, 1e-3, 1e-4, 1e-5):
    B, t = 2 * math.log2(1 / nu), -2 * math.log1p(-nu)
    j = np.arange(1, int(60 / t) + 1)
    total = np.minimum(1 / np.expm1(j * t), B).sum()
    exact = B * math.log(1 + 1 / B) + math.log(1 + B)
    x0 = math.log(1 + 1 / B)
    num = B * x0 + quad(lambda x: 1 / math.expm1(x), x0, 1, epsrel=1e-12)[0] + quad(lambda x: 1 / math.expm1(x), 1, 60, epsrel=1e-12)[0]
    high("gate_integral", abs(num / exact - 1))
    low("gate_sum", exact / t - total)
    low("gate_sum", (1 + math.log(1 + B)) / (2 * nu) - exact / t)
    eta, r = (1 - (1 - nu) ** 2) / 2, (1 - nu) ** 2
    y = r ** j
    low("gate_sum", (math.pi ** 2 / 6 / t + exact / t) - np.minimum(y / (1 - eta - y), B).sum())

d = dict(worst=worst, values=values)
SIGN = dict(closed_form=1, minimized=1, mono_law=1, mono_cross=1, compression=1, shift_ratio=1, gate_sum=1, concavity=-1,
            register_size=1, register_gain=1, register_noise=1, register_bound=1)
TOL = dict(mono_identity=1e-14, descent=1e-12, gauss=1e-10, weak_noise=0.02, shift_series=1e-9, gate_integral=1e-9)


def passed():
    return (all(s * worst[name] >= -1e-12 for name, s in SIGN.items()) and all(worst[name] <= tol for name, tol in TOL.items())
            and set(SIGN) | set(TOL) == set(worst))


if __name__ == "__main__":
    for name, value in worst.items():
        print(f"  {name:15s} {value: .3e}")
    print("  ratio of the shift register to the cap: %.4f (q = 0.01) ... %.4f (q = 0.999); limits %.4f and %.4f"
          % (ratio[0], ratio[-1], *values["shift_ratio"]["limits"]))
    print("  kappa_k minus its asymptotic form:", {k: round(v, 5) for k, v in values["kappa_asymptotics"].items()})
    print("  register size, bits of 1/p (bound S17, exact chain, k Lambda):", values["register"])
    assert passed(), "a stated step fails on the grid"
