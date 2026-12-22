"""Deterministic checks of the closed formulas and constants in the proofs of the current manuscript.

Run from paper/prl-source/checks:  python3 verify_constants.py        (about ten seconds)
scripts/reproduce_paper.py runs this file with runpy and asserts on the dict d["worst"].  The operator inequalities
are tested on random instances by verify_inequalities.py, the bounds and quoted numbers by ../sim/exact_rate.py --check,
the finite registers by ../sim/collective_memory.py --check, and the constants of Theorem 2 by ../sim/noisy_gates.py
--check.  Precision: float64, mpmath with 30 digits for Gaussian tails.  No randomness.  These are numerical checks of
stated steps on grids, not proofs.

Entries of "worst" (">= 0" and "<= 0" up to rounding, "~ 0" relative error):
  theorem_1     >= 0  k Lambda + 2 eta k sum_j x^j/(1-x^j)^2 + 1/eta + 1 + log2(1/eps) minus the exponent of Eq. (S7), and
                      (1-x)/k - a_m, at the eta and m chosen in the proof of Theorem 1(i)
  compression   >= 0  Lemma S9(i): T(y)^2 - y^2 - 2 kappa_k for y >= 0
  concavity     <= 0  Lemma S9(i): second differences of u -> -ln PhiBar(sqrt u)
  noise         >= 0  Lemma S9(ii): bound on E exp[-A (q z + s g)_+^2] minus the exact value
  gauss         ~ 0   the closed form of that expectation versus numerical integration
  recursion     ~ 0   Theorem S7: A_j q^2/(1 + 2 A_j s^2) = A_{j+1}
  tail          >= 0  Theorem S7: exp(-A_1 z^2)/2 - PhiBar(q z/s)
  limit_chain   >= 0  Theorem S7: 1 - beta (1 + F)/F, with an upper bound on beta from the chain (S12)
  weak_noise    ~ 0   Lambda(e^{-t}) = [ln(1/t) + gamma]/t + 1/4 + O(t): largest |remainder|/t
  register_size  >= 0  Theorem S10: sqrt(N)/2 - z_max, H - omega, and a - 1 for every compression with z <= z_max
  register_gain  >= 0  Theorem S10: z^2 - y_+^2 - 2 kappa for every compression with z <= z_max
  register_noise >= 0  Theorem S10: exponents of the bounds on E exp(-lambda y'), on the probability of a wrong majority,
                       and on E exp(-A_j y'_+^2) minus the exact ones, from the exact law of the noise
  register_bound >= 0  Theorem S10: log2 of the bound (S13) minus log2 p_{N,M} of the worst-case chain, M = 1..60
  shift_series  ~ 0   Eq. (S16): entropies versus series
  shift_ratio   >= 0  Sec. VII: increments of the ratio to the cap on a grid of q
  gate_sum      >= 0  Prop. S13: every bound on the sum minus the sum
  gate_integral ~ 0   Prop. S13: value of the integral
"""
import math
import sys
from pathlib import Path

import mpmath as mpm
import numpy as np
from scipy.integrate import quad
from scipy.special import log_ndtr, ndtr, ndtri_exp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
import collective_memory as cm  # noqa: E402
import exact_rate as er  # noqa: E402

worst, values = {}, {}


def low(name, x):
    worst[name] = min(worst.get(name, math.inf), float(x))


def high(name, x):
    worst[name] = max(worst.get(name, -math.inf), float(x))


# ----------------------------------------------------------------------------------- Theorem 1(i): the choice of eta and m
for q in (0.02, 0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.99, 0.995):
    x = q * q
    S, L = er.rate_curvature(q), er.rate(q)                                # S = sum_j x^j/(1-x^j)^2
    for b in (1, 1.5, 2, 3, 5, 8, 13, 30, 100, 1e3, 1e4, 1e6):
        eta = min((1 - x) / 2, b ** -0.5)
        m = math.ceil(math.log(4 * b / (1 - x) ** 2) / math.log(1 / x))
        low("theorem_1", (1 - x) / b - 2 * x ** m / (1 - eta - x ** m))
        for eps in (0.9, 0.5, 0.01, 1e-6, 1e-12):
            low("theorem_1", b * L + 2 * eta * b * S + 1 / eta + 1 + math.log2(1 / eps) - er.exponent(b, q, eps, m, eta))

# ----------------------------------------------------------------------------------- Lemma S9 and Theorem S7
mpm.mp.dps = 30


def log_tail(z):
    return mpm.log(mpm.erfc(z / mpm.sqrt(2)) / 2)


for k in (1, 2, 3, 5, 8, 13, 20):
    y0 = mpm.findroot(lambda z: log_tail(z) + (k + 1) * mpm.log(2), mpm.sqrt(2 * k * mpm.log(2)) + 0.3)
    assert abs(float(y0 ** 2 / 2) / er.kappa(k) - 1) < 1e-10               # kappa_k = T(0)^2/2, PhiBar(T(0)) = 2^-(k+1)
    for i in range(0, 97):
        y = mpm.mpf(i) / 8
        T = mpm.findroot(lambda z: log_tail(z) - log_tail(y) + k * mpm.log(2), mpm.sqrt(y * y + 2 * k * mpm.log(2)) + 0.3)
        low("compression", T ** 2 - y ** 2 - y0 ** 2)
g = [-log_tail(mpm.sqrt(mpm.mpf(i) / 20)) for i in range(0, 2001)]
high("concavity", max(g[i + 1] - 2 * g[i] + g[i - 1] for i in range(1, 2000)))
for q in np.linspace(0.05, 0.99, 48):
    x, s = q * q, math.sqrt(1 - q * q)
    A = [x ** j / (1 - x ** j) / 2 for j in range(1, 62)]
    high("recursion", max(abs(A[j] * x / (1 + 2 * A[j] * s * s) / A[j + 1] - 1) for j in range(60)))
    z = np.linspace(0, 12, 49)
    low("tail", (0.5 * np.exp(-A[0] * z ** 2) - ndtr(-q * z / s)).min())
    for a in np.geomspace(1e-3, 100, 21):
        root = math.sqrt(1 + 2 * a * s * s)                                # exact: the parts y < 0 and y >= 0 of the integral
        exact = ndtr(-q * z / s) + np.exp(-a * x * z ** 2 / root ** 2) / root * ndtr(q * z / (s * root))
        low("noise", (np.exp(-a * x * z ** 2 / root ** 2) - exact).min())
        if q in (0.05, 0.99) or abs(q - 0.89) < 1e-9:
            num = quad(lambda t: math.exp(-a * max(q * 3 + s * t, 0) ** 2 - t * t / 2) / math.sqrt(2 * math.pi), -12, 12,
                       points=[-q * 3 / s] if q * 3 / s < 12 else None, limit=400, epsabs=1e-14)[0]
            high("gauss", abs(num - exact[12]))


def wrong_majority(k, q, h=0.02, top=14.0):
    """Upper bound on lim_t Pr[y_t < 0] for the chain (S12): on a grid, every state is replaced by the lower end of its cell."""
    s, edges = math.sqrt(1 - q * q), np.arange(-7, top + h / 2, h)
    lower = np.concatenate([[-40.0], edges])
    T = -ndtri_exp(log_ndtr(-lower) - k * math.log(2))
    cdf = ndtr((edges[None, :] - q * T[:, None]) / s)
    kernel = np.diff(np.hstack([np.zeros((len(T), 1)), cdf, np.ones((len(T), 1))]), axis=1)
    lost, law, last = ndtr(-q * T / s), np.eye(1, len(T))[0], 1.0
    for _step in range(3000):
        value, law = float(law @ lost), law @ kernel
        if abs(value - last) < 1e-12 * value:
            break
        last = value
    return value


for q in (0.5, 0.7, 0.9):
    for k in (1, 2, 3, 5):
        F = math.exp(-er.kappa(k) * er.rate(q))
        low("limit_chain", 1 - wrong_majority(k, q) / (F / (1 + F)))
values["kappa_asymptotics"] = {k: er.kappa(k) - (k * math.log(2) - 0.5 * math.log(math.pi * k * math.log(2)))
                               for k in (10, 100, 1000, 100000)}           # -> 0

# ----------------------------------------------------------------------------------- Theorem S10: register size
cases = 0
for q in (0.3, 0.5, 0.7, 0.9, 0.95):
    s2 = 1 - q * q
    for k in (2, 4, 5, 8, 13, 30, 60):
        for N in (101, 401, 1601):
            if N < 16 * k / s2:
                continue
            cases += 1
            H, root = (N - 1) // 2, math.sqrt(N)
            aZ, Z, gain, zeta = cm.register_constants(N, k, q)
            low("register_size", root / 2 - Z)
            image = np.array(cm.worst_image(N, k))                         # omega(w), w = 0..N
            y, z = np.maximum(N - 2 * np.arange(N + 1), 0) / root, (N - 2 * image) / root
            low("register_size", min((image[z <= Z] - 1).min(), H - image.max()))
            low("register_gain", (z ** 2 - y ** 2 - gain)[z <= Z].min())
            a = np.unique(np.linspace(aZ, H, 40).astype(int))
            zz = (N - 2 * a) / root
            for f in np.linspace(0, 1, 21):                                # 0 <= lambda <= q z/s^2
                u = f * q * zz / s2
                exact = ((N - a) * np.log(np.cosh(u / root) - q * np.sinh(u / root))
                         + a * np.log(np.cosh(u / root) + q * np.sinh(u / root)))
                low("register_noise", (-q * u * zz + s2 * (1 + zeta) * u ** 2 / 2 - exact).min())
            A = [q ** (2 * j) / (1 - q ** (2 * j)) / (2 * (1 + zeta)) for j in range(1, 14)]
            for a_, z_ in list(zip(a, zz))[::4]:
                law, after = cm.disagreement_law(N, int(a_), (1 - q) / 2), np.maximum(N - 2 * np.arange(N + 1), 0) / root
                if law[H + 1:].sum() > 0:
                    low("register_noise", -A[0] * z_ ** 2 - math.log(law[H + 1:].sum()))
                for j in range(12):
                    low("register_noise", -A[j + 1] * z_ ** 2 - math.log((law * np.exp(-A[j] * after ** 2)).sum()))
tight = {}
for N, k, q in ((801, 30, 0.5), (1601, 60, 0.5), (1601, 30, 0.7), (1201, 13, 0.9)):
    bound, exact = cm.register_bounds(N, k, q, 60), np.log2(cm.error_probabilities(N, k, q, 60))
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

# ----------------------------------------------------------------------------------- Proposition S13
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
    low("gate_sum", (1 + 1e-9 - y / (1 - eta - y) * np.expm1(j * t) / 2).min())          # equality at j = 1
    low("gate_sum", 2 * exact / t - np.minimum(y / (1 - eta - y), B).sum())

d = dict(worst=worst, values=values)
SIGN = dict(theorem_1=1, compression=1, noise=1, tail=1, limit_chain=1, shift_ratio=1, gate_sum=1, concavity=-1,
            register_size=1, register_gain=1, register_noise=1, register_bound=1)
TOL = dict(recursion=1e-12, gauss=1e-10, weak_noise=0.02, shift_series=1e-9, gate_integral=1e-9)


def passed():
    return (all(s * worst[name] >= -1e-12 for name, s in SIGN.items()) and all(worst[name] <= tol for name, tol in TOL.items())
            and set(SIGN) | set(TOL) == set(worst))


if __name__ == "__main__":
    for name, value in worst.items():
        print(f"  {name:15s} {value: .3e}")
    print("  ratio of the shift register to the cap: %.4f (q = 0.01) ... %.4f (q = 0.999); limits %.4f and %.4f"
          % (ratio[0], ratio[-1], *values["shift_ratio"]["limits"]))
    print("  kappa_k minus its asymptotic form:", {k: round(v, 5) for k, v in values["kappa_asymptotics"].items()})
    print("  register size, bits of 1/p (bound S13, exact chain, k Lambda):", values["register"])
    assert passed(), "a stated step fails on the grid"
