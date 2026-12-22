"""Print the simulation numbers quoted in the Letter and the Supplemental Material, from the result files, and assert
the statements of the text about them, about the washout, and about the cooling reservoir (Secs. VIII, IX, and X)."""
import json, os
import numpy as np
from scipy.stats import binom

R = json.load(open("results_main.json"))
C = json.load(open("results_cold.json"))
N = json.load(open("results_noise.json"))
T = json.load(open("results_tau.json"))


def get(L, **kw):
    out = [e for e in L if all(e.get(k) == v for k, v in kw.items())]
    assert len(out) == 1, (kw, len(out))
    return out[0]


def m(e):
    return float(np.mean(e["W"]))


print("== size scan (q = 0.9): mean W per n")
for model in ("ising", "haar"):
    for k in (1, 2):
        ns = sorted(e["n"] for e in R if e["model"] == model and e["k"] == k)
        means = {n: round(m(get(R, model=model, n=n, k=k)), 1) for n in ns}
        print(f"  {model} k={k}: {means}   range of means {min(means.values())}-{max(means.values())}")
print("== n = 8 versus k (q = 0.9): mean W; 'input' = all input qubits carry the input, 'cold' = extra qubits in |0>")
for model in ("ising", "haar"):
    print(f"  {model} input:", {k: round(m(get(R, model=model, n=8, k=k)), 1) for k in (1, 2, 3, 4)})
    print(f"  {model} cold :", {k: round(m(get(C, model=model, n=8, k=k)), 1) for k in (2, 3, 4)})
print("== weak noise (n = 6, k = 1, the same six reservoirs at every q)")
for model in ("ising", "haar"):
    pts = {0.9: get(R, model=model, n=6, k=1)["W"]}
    for e in N:
        if e["model"] == model:
            pts[e["q"]] = e["W"]
    for q, w in sorted(pts.items()):
        print(f"  {model} q={q}: W={w}  mean {np.mean(w):.1f}")
print("== evolution time (Ising, n = 6, k = 1, q = 0.9; the same couplings at every J*dt)")
for e in T:
    print(f"   J*dt={e['tau']}: W={e['W']}  mean {m(e):.1f}")
print("== washout: largest number of steps and largest residual")
for name, L in (("q = 0.9", R + C + T), ("q > 0.9", N)):
    steps = max(max(w["steps"]) for e in L for w in e["washout"])
    res = max(w["residual"] for e in L for w in e["washout"])
    print(f"   {name}: up to {steps} steps, residual <= {res:.1e}")
print("== which history pair sets W in the main runs")
cnt = {"history": 0, "single": 0, "tie": 0}
for e in R:
    for p in e["parts"]:
        h = max(v for k_, v in p.items() if k_.startswith("history"))
        s = max(v for k_, v in p.items() if k_.startswith("single"))
        cnt["history" if h > s else "single" if s > h else "tie"] += 1
print("  ", cnt)
if os.path.exists("validate_pairs.json"):
    V = json.load(open("validate_pairs.json"))
    gain = [v["W_extended"] - v["W"] for v in V]
    print(f"== validation: largest gain of the extended set of history pairs: {max(gain)} time steps "
          f"over {len(V)} realizations (gains: {sorted(set(gain))})")

# ---------------------------------------------------------------------- statements of the Letter and Supplemental Sec. X
mean = lambda L, **kw: m(get(L, **kw))
idle = 1 + max(l for l in range(1000) if 0.9 ** (l + 1) > 0.01)                          # an idle qubit: 43 steps
assert idle == 43 and max(max(e["W"]) for e in R + C + T) < idle, "a reservoir beats the idle qubit at q = 0.9"
for e in N:
    assert e["q"] == 1 or max(e["W"]) < np.log(100) / -np.log(e["q"]), "a reservoir beats the idle qubit at weak noise"
isi = [mean(R, model="ising", n=n, k=1) for n in range(3, 10)]
haar = [mean(R, model="haar", n=n, k=1) for n in range(3, 10)]
assert 16 <= min(isi) and max(isi) < 18.5, isi                                           # "between 16 and 18 steps"
assert round(haar[0]) == 9 and round(haar[-1]) == 4 and all(b <= a for a, b in zip(haar, haar[1:])), haar
for model in ("ising", "haar"):                                                          # memory falls with k, input or not
    w = [mean(R, model=model, n=8, k=k) for k in (1, 2, 3, 4)]
    c = [w[0]] + [mean(C, model=model, n=8, k=k) for k in (2, 3, 4)]
    assert all(b <= a for a, b in zip(w, w[1:])) and all(b <= a for a, b in zip(c, c[1:])) and w[-1] < w[0] and c[-1] < c[0]
tau = {e["tau"]: m(e) for e in T}
assert all(16 <= v <= 23 for t, v in tau.items() if t >= 1), tau                         # J dt from 1 to 30
assert len(V) == 24 and max(gain) <= 1
per_k = lambda L, model, ks: [round(mean(L, model=model, n=8, k=k)) for k in ks]
assert per_k(R, "ising", (1, 2, 3, 4)) == [18, 13, 10, 8] and per_k(C, "ising", (2, 3, 4)) == [11, 8, 6]
assert per_k(R, "haar", (1,)) == [4] and per_k(C, "haar", (2, 3, 4)) == [4, 3, 3]
quiet = {e["model"]: e["W"] for e in N if e["q"] == 1}                                   # the noiseless limit
assert sorted(quiet["ising"])[0] == 75 and sorted(quiet["ising"])[4:] == [118, 539] and set(quiet["haar"]) == {13}
assert cnt == {"history": 94, "single": 5, "tie": 81}, cnt
wash = lambda L, key: max(max(np.atleast_1d(w[key])) for e in L for w in e["washout"])
assert wash(R + C + T, "steps") == 130 and wash(N, "steps") == 2360 and wash(R + C + T + N, "residual") <= 1e-6

# ---------------------------------------------------------------------- washout of copies and cooling reservoir, recomputed
def tv(m, L, q=0.9):
    """Trace distance after L steps between m qubits that started in |0...0> and in |1...1> (Sec. VIII)."""
    a, j = (1 + q ** L) / 2, np.arange(m + 1)
    return 0.5 * np.abs(binom.pmf(j, m, a) - binom.pmf(j, m, 1 - a)).sum()


E = json.load(open("exact_numbers.json"))
for m_, t_ in list(zip(E["washout_time"]["m"], E["washout_time"]["t"]))[::6]:
    assert tv(m_, t_) <= 0.01 < tv(m_, t_ - 1), (m_, t_)
    low, high = np.log(m_ * 0.99 / 2) / (-2 * np.log(0.9)), np.ceil(np.log(np.sqrt(m_) / 0.01) / -np.log(0.9))
    assert low <= t_ <= high, (m_, low, t_, high)


def vote_error(n, q=0.9, g=0.3, longest=60):
    """Error p_f of the cooling reservoir (Sec. IX) from exact binomial tails, for the best cooling time t_c < longest."""
    p, qg, best = (1 - q) / 2, q * (1 - g), 1.0
    for tc in range(1, longest):
        mu, r = p / (1 - qg) + qg ** tc * (1 - p / (1 - qg)), (n - 2) // (tc + 1)
        if mu < 0.5 and r >= 1:
            cut = int(np.ceil((p + qg / 2) * r - 1e-12))
            best = min(best, max(binom.sf(cut - 1, r, p + qg * mu), binom.cdf(cut - 1, r, p + qg * (1 - mu))))
    return best


assert all(vote_error(n) > 1e-6 for n in range(4, 1010)) and vote_error(1010) < 1e-6      # the smallest register
assert vote_error(17500, 0.99, 0.01, 800) > 1e-6 > vote_error(18500, 0.99, 0.01, 800)      # 1% damping: about 18 000 qubits
p15 = binom.sf(7, 15, 0.05)                                                              # 32 qubits, 17 of them input qubits
assert 1.8e-7 <= p15 < 1.85e-7, p15
print("== all statements about standard reservoirs, the washout, and the cooling reservoir hold")
