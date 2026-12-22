"""Fig. S3: standard reservoirs (six Ising and six Haar-random reservoirs, mean and standard deviation, eps = 0.01).
  a  memory depth versus the noise per time step (n = 6, k = 1), compared with an idle qubit and the noiseless limit
  b  memory depth of the Ising reservoirs versus the evolution time per time step (n = 6, k = 1, q = 0.9)
  c  memory depth versus the number of input qubits (n = 8, q = 0.9): all of them carry the input (filled), or only the
     first one does and the others are reinitialized in |0> (open); both protocols use the same unitaries
Reads ../sim/results_main.json, results_noise.json, results_tau.json, and results_cold.json.  Greys = standard reservoirs."""
import json
import sys
from math import log
sys.path.insert(0, ".")
from figstyle import *
import numpy as np
setup()
R, N, TAU, COLD = (json.load(open("../sim/results_%s.json" % f)) for f in ("main", "noise", "tau", "cold"))
STY = {"ising": dict(color=ISING, mk="D", ms=4.3, name="Ising"),
       "haar": dict(color=HAAR, mk="^", ms=4.8, name="Haar")}
IDLE = dict(color=INK, lw=1.0, ls=(0, (4, 2.5)))
eps = 0.01
IDLE_DEPTH = 1 + max(l for l in range(1000) if 0.9 ** (l + 1) > eps)                       # 43 steps


def depths(runs, model, n, k):
    return next(e["W"] for e in runs if e["model"] == model and e["n"] == n and e["k"] == k)


def points(ax, x, W, model, **kw):
    st = STY[model]
    ax.errorbar(x, [np.mean(w) for w in W], yerr=[np.std(w) for w in W], fmt=st["mk"], ms=st["ms"], color=st["color"],
                mec=darker(st["color"], 0.6), mew=0.8, ecolor=darker(st["color"], 0.7), elinewidth=0.8, zorder=3, **kw)


fig = figure(TEXTWIDTH, 2.0)
a, b, c = even_row(fig, 3, left=0.47, right=0.06, gap=0.62)

# ------------------------------------------------------------------------------------------- a: weak noise
qq = np.linspace(0.85, 0.9995, 400)
a.plot(1 - qq, np.log(1 / eps) / -np.log(qq), zorder=1, **IDLE)
label(a, 1.0e-3, 9e3, "idle qubit", ha="right", va="bottom")
for model in ("ising", "haar"):
    W = {e["q"]: e["W"] for e in R + N if e["model"] == model and e["n"] == 6 and e["k"] == 1}   # the same six reservoirs
    qs = sorted(q for q in W if q < 1)
    a.plot([1 - q for q in qs], [np.mean(W[q]) for q in qs], color=STY[model]["color"], lw=0.9, zorder=2)
    points(a, [1 - q for q in qs], [W[q] for q in qs], model, label=STY[model]["name"])
    a.axhline(np.mean(W[1.0]), color=STY[model]["color"], lw=0.9, ls=(0, (1, 1.5)), zorder=1)
a.plot([], [], color=INK, lw=0.9, ls=(0, (1, 1.5)), label="noiseless limit")
a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(0.16, 8e-4); a.set_ylim(2, 2e5)
a.set_xticks([0.1, 0.01, 0.001]); a.set_xticklabels([r"$10^{-1}$", r"$10^{-2}$", r"$10^{-3}$"])
legend(a, loc="upper left", handlelength=1.4, borderaxespad=0.4)
xlabel(a, "Noise per time step", "1-q")
ylabel(a, "Memory depth", r"W(\varepsilon)")
panel(a, "a", "Weak noise", r"$n=6$, $k=1$")

# ------------------------------------------------------------------------------------------- b: evolution time
t = [e["tau"] for e in TAU]
b.plot(t, [np.mean(e["W"]) for e in TAU], color=ISING, lw=0.9)
points(b, t, [e["W"] for e in TAU], "ising", label="Ising")
b.axhline(IDLE_DEPTH, **IDLE)
label(b, 0.25, 41.6, "idle qubit", ha="left", va="top")
b.set_xscale("log"); b.set_xlim(0.2, 45); b.set_ylim(0, 48)
b.set_xticks([0.3, 1, 3, 10, 30]); b.set_xticklabels(["0.3", "1", "3", "10", "30"])
legend(b, loc="center right", handlelength=1.0, borderaxespad=0.4)
xlabel(b, "Evolution time per step", r"J\Delta t")
ylabel(b, "Memory depth", r"W(\varepsilon)")
panel(b, "b", "Ising dynamics", r"$n=6$, $k=1$")

# ------------------------------------------------------------------------------------------- c: input qubits
c.axhline(IDLE_DEPTH, zorder=1, **IDLE)
label(c, 0.68, 41.6, "idle qubit", ha="left", va="top")
ks = np.array([1, 2, 3, 4])
for model in ("ising", "haar"):
    full = [depths(R, model, 8, k) for k in ks]
    cold = full[:1] + [depths(COLD, model, 8, k) for k in ks[1:]]
    for shift, W, ls, kw in ((-0.06, full, "-", {}), (0.06, cold, (0, (3, 2)), dict(mfc="white"))):
        c.plot(ks + shift, [np.mean(w) for w in W], color=STY[model]["color"], lw=0.9, ls=ls, zorder=2)
        points(c, ks + shift, W, model, label="%s, %s" % (STY[model]["name"], "all input" if ls == "-" else r"one input"), **kw)
    print("figS3:", model, "all", [round(np.mean(w), 1) for w in full], "one", [round(np.mean(w), 1) for w in cold])
c.set_xlim(0.6, 4.4); c.set_ylim(0, 48); c.set_xticks(ks)
legend(c, loc="upper right", handlelength=1.0, borderaxespad=0.4, bbox_to_anchor=(1.0, 0.84))
xlabel(c, "Input qubits", "k")
ylabel(c, "Memory depth", r"W(\varepsilon)")
panel(c, "c", "More input qubits", r"$n=8$")
save(fig, "figS3.pdf")
