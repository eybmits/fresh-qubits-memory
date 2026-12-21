"""Supplemental figures.  Same style and palette as the main-text figures.
  figS1.pdf  the collective memory: polarization before and after compression, validation of the bound p_N
  figS2.pdf  standard reservoirs: memory depth versus system size, number of input qubits, and noise
Read ../sim/collective_memory.json (written by collective_memory.py) and ../sim/results_{main,cold,noise}.json
(simulation campaign of qrc_sim.py)."""
import json
import sys
from math import log
sys.path.insert(0, ".")
from figstyle import *
setup()
R = json.load(open("../sim/results_main.json"))
COLD = json.load(open("../sim/results_cold.json"))
NOISE = json.load(open("../sim/results_noise.json"))
CM = json.load(open("../sim/collective_memory.json"))
q, eps = 0.9, 1e-2
W_IDLE = 1 + max(l for l in range(1000) if q ** (l + 1) > eps)          # one qubit that holds the input: 43
STY = {"ising": dict(color=ISING, mk="D", ms=4.0, name="Ising"),
       "haar": dict(color=HAAR, mk="^", ms=4.6, name="Haar")}
IDLE = dict(color=INK, lw=1.0, ls=(0, (4, 2.5)))

# ============================================================== Fig. S1: the collective memory
fig = figure(4.70, 1.95)
a, b = even_row(fig, 2, left=0.50, right=0.08, gap=0.66)
# a: laws of the signed polarization y = (N - 2 nu)/sqrt(N) of the worst-case chain, relative to the stored bit, right
# after compression and right after noise (bins of width 0.25 in y; probability per unit y)
dist = CM["distribution"]
edges = np.arange(-4.5, 12.01, 0.25)
for ykey, pkey, col, lab, z in (("y_compressed", "log10p_compressed", BLUE_DARK, "after compression", 4),
                                ("y_noise", "log10p_noise", RED, "after noise", 3)):
    h, _ = np.histogram(np.array(dist[ykey]), bins=edges, weights=10 ** np.array(dist[pkey]))
    dens = h / 0.25
    ok = dens > 0
    a.step(edges[:-1][ok], dens[ok], where="post", color=col, lw=1.3, zorder=z, label=lab)
a.axvspan(-4.5, 0, color=RED_FILL, lw=0, zorder=0)
label(a, -2.25, 1e-3, "bit\nlost", color=RED_DARK, ha="center", va="center", linespacing=1.05)
a.set_yscale("log"); a.set_xlim(-4.5, 11); a.set_ylim(1e-26, 10)
a.set_yticks([1e-24, 1e-16, 1e-8, 1]); a.minorticks_off()
legend(a, loc="lower right", handlelength=1.2, borderaxespad=0.4)
xlabel(a, "Polarization", "y")
ylabel(a, "Probability density")
a.yaxis.labelpad = 1.5
panel(a, "a", "Mechanism", r"$N=6401$, $k=8$")
# b: stationary crossing rate of the full register dynamics versus the bound p_N
V = CM["validation"]
for qq, col, mk in ((0.5, BLUE_LIGHT, "o"), (0.7, BLUE, "s"), (0.9, BLUE_DARK, "D")):
    rows = [v for v in V if abs(v["q"] - qq) < 1e-9]
    b.plot([v["bound"] for v in rows], [v["true_rate"] for v in rows], mk, ms=3.6, color=col, mec="white", mew=0.4,
           label=r"$q=%g$" % qq, zorder=3)
lim = (3e-7, 0.5)
b.plot(lim, lim, color=INK, lw=1.0, ls=(0, (4, 2.5)), zorder=2)
b.set_xscale("log"); b.set_yscale("log"); b.set_xlim(*lim); b.set_ylim(*lim)
b.set_xticks([1e-6, 1e-4, 1e-2]); b.set_yticks([1e-6, 1e-4, 1e-2]); b.minorticks_off()
legend(b, loc="upper left", handlelength=0.8, borderaxespad=0.4)
xlabel(b, "Bound", "p_N")
ylabel(b, "True crossing rate")
panel(b, "b", "Validation", r"$N\le17$")
save(fig, "figS1.pdf")
ratio = [v["bound"] / v["true_rate"] for v in V]
assert min(ratio) > 1 - 1e-9, "a true rate lies above the bound"          # equal at N = 7, k = 6, up to rounding
print("figS1: bound / true rate from %.3g to %.3g" % (min(ratio), max(ratio)))


# ============================================================== Fig. S2: standard reservoirs
def get(rows, model, n, k):
    return np.array(next(e["W"] for e in rows if e["model"] == model and e["n"] == n and e["k"] == k), float)


def points(ax, x, W, model, filled=True, lab=None, line=True):
    st = STY[model]
    mu, sd = [w.mean() for w in W], [w.std() for w in W]
    if line:
        ax.plot(x, mu, color=st["color"], lw=0.9, zorder=2, ls="-" if filled else (0, (1.5, 1.5)))
    ax.errorbar(x, mu, yerr=sd, fmt=st["mk"], ms=st["ms"], color=st["color"], mfc=st["color"] if filled else "white",
                mec=darker(st["color"], 0.6), mew=0.8, ecolor=darker(st["color"], 0.7), elinewidth=0.8, zorder=3, label=lab)


fig = figure(TEXTWIDTH, 1.95)
a, b, c = even_row(fig, 3, left=0.42, right=0.06, gap=0.58)
for ax in (a, b):
    ax.axhline(W_IDLE, zorder=1, **IDLE)
    ax.set_ylim(0, 50); ax.set_yticks([0, 20, 40])
label(a, 2.7, W_IDLE - 1.6, "idle qubit", ha="left", va="top")
for model in ("ising", "haar"):
    for k, filled in ((1, True), (2, False)):
        ns = [n for n in range(3, 10) if n >= k + 2]
        points(a, np.array(ns) + (-0.08 if k == 1 else 0.08), [get(R, model, n, k) for n in ns], model, filled,
               r"%s, $k=%d$" % (STY[model]["name"], k))
a.set_xlim(2.5, 9.5); a.set_xticks(range(3, 10))
legend(a, loc="center", bbox_to_anchor=(0.5, 0.60), ncol=2, handlelength=0.9, handletextpad=0.3, columnspacing=0.7,
       borderpad=0.35)
xlabel(a, "System size", "n"); ylabel(a, "Memory depth", r"W(\varepsilon)")
panel(a, "a", "Size hardly helps", r"$q=0.9$")
label(b, 0.6, W_IDLE - 1.6, "idle qubit", ha="left", va="top")
for model in ("ising", "haar"):
    ks = np.arange(1, 5)
    points(b, ks - 0.05, [get(R, model, 8, k) for k in ks], model, True, r"%s, input on all" % STY[model]["name"])
    points(b, ks[1:] + 0.05, [get(COLD, model, 8, k) for k in ks[1:]], model, False, r"%s, input on one" % STY[model]["name"])
b.set_xlim(0.5, 4.5); b.set_xticks([1, 2, 3, 4])
legend(b, loc="center right", bbox_to_anchor=(0.985, 0.60), handlelength=0.9, handletextpad=0.3, borderpad=0.35)
xlabel(b, "Input qubits", "k"); ylabel(b, "Memory depth", r"W(\varepsilon)")
panel(b, "b", "Input qubits cost memory", r"$n=8$")
qq = np.linspace(0.85, 0.9995, 400)
c.plot(1 - qq, np.log(1 / eps) / -np.log(qq), zorder=1, **IDLE)
label(c, 7.5e-3, 1.7e3, "idle qubit", ha="right", va="center")
label(c, 2.4e-2, 62, "Ising", ha="right", va="center")
label(c, 3.0e-2, 4.6, "Haar", ha="right", va="center")
label(c, 1.7e-3, 2.6e2, "no noise", ha="right", va="center")
for model in ("ising", "haar"):
    pts = {e["q"]: np.array(e["W"], float) for e in R + NOISE if e["model"] == model and e["n"] == 6 and e["k"] == 1}
    qs = sorted(v for v in pts if v < 1)
    points(c, [1 - v for v in qs], [pts[v] for v in qs], model, True, STY[model]["name"])
    c.axhline(pts[1.0].mean(), color=STY[model]["color"], lw=0.9, ls=(0, (1, 1.5)), zorder=1)
c.set_xscale("log"); c.set_yscale("log"); c.set_xlim(0.16, 8e-4); c.set_ylim(2, 6e3)
c.set_xticks([0.1, 0.01, 0.001]); c.set_xticklabels([r"$10^{-1}$", r"$10^{-2}$", r"$10^{-3}$"]); c.minorticks_off()
xlabel(c, "Noise per step", "1-q"); ylabel(c, "Memory depth", r"W(\varepsilon)")
panel(c, "c", "Weak noise", r"$n=6$, $k=1$")
save(fig, "figS2.pdf")
print("figS2: idle qubit", W_IDLE)
