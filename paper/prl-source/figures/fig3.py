"""Fig. 3 of the Letter: the memory limit, q = 0.9 and eps = 0.01.
  a  log2 W / k versus k: no reservoir enters the red region (explicit upper bound), and the blue region is attained
     (explicit lower bound of the algorithmic-cooling reservoir); both converge to the exact rate (dashed).  Squares: rigorous
     lower bounds of algorithmic-cooling reservoirs with a register of 6401 qubits.
  b  memory depth versus the number of retained qubits: algorithmic-cooling reservoirs (rigorous lower bounds), the size limit
     (red region: excluded for every k), and the upper bound at each k (red marks).
Reads ../sim/exact_rate.json and ../sim/collective_memory.json.  Colours as in figstyle.py: blue = memories and lower
bounds, red = upper bounds, black dashed = exact rate."""
import json
import sys
from math import log, log10
sys.path.insert(0, ".")
from figstyle import *
setup()
ER = json.load(open("../sim/exact_rate.json"))
CM = json.load(open("../sim/collective_memory.json"))
q, eps = 0.9, 0.01
rate = next(r["rate"] for r in ER["rates"] if r["q"] == q)
B = ER["bounds"]["0.9"]
k = np.array(B["k"], float)
up = np.array(B["log2_ceiling"])
lo = np.array([np.nan if v is None else v for v in B["log2_lower"]], float)
EXACT = dict(color=INK, lw=1.0, ls=(0, (4, 2.5)))

fig = figure(TEXTWIDTH, 2.05)
a, b = even_row(fig, 2, left=0.42, right=0.30, gap=0.72)

# ------------------------------------------------------------------------------------------- a: rate versus k
TOP = 36
low = np.where(np.isnan(lo) | (lo < 0), 0, lo) / k
a.fill_between(k, up / k, TOP, color=RED_FILL, lw=0, zorder=0.5)
a.fill_between(k, 0, low, color=BLUE_FILL, lw=0, zorder=0.5)
a.axhline(rate, zorder=2, **EXACT)
a.plot(k, up / k, color=RED, lw=1.6, zorder=3)
a.plot(k, lo / k, color=BLUE, lw=1.6, zorder=3)
f = sorted((r for r in CM["finite_q09"] if r["N"] == 6401), key=lambda r: r["k"])
SQ = dict(ms=4.0, color=BLUE_DARK, mec=darker(BLUE_DARK, 0.6), mew=0.7, ls="none", marker="s")
a.plot([r["k"] for r in f], [log(r["W"]) / log(2) / r["k"] for r in f], zorder=4, **SQ)
a.set_xscale("log"); a.set_xlim(1, 1e6); a.set_ylim(0, TOP)
a.set_xticks([1, 1e2, 1e4, 1e6]); a.set_yticks([0, 10, 20, 30]); a.minorticks_off()
label(a, 7e5, 33.6, "no reservoir remembers this long", color=RED_DARK, bold=True, ha="right", va="top")
label(a, 7e5, 0.25, r"attainable with $\bm k$ input qubits", color=BLUE_DARK, bold=True, ha="right", va="bottom")
label(a, 7e5, rate + 0.9, r"exact rate $\Lambda(q^2)=%.1f$" % rate, ha="right", va="bottom")
label(a, 9.0, 19.2, "upper bound", color=RED_DARK, ha="left", va="center")
label(a, 33, 7.7, "lower bound", color=BLUE_DARK, ha="left", va="center")
a.plot(75, 4.95, zorder=4, **SQ)                                                           # key of the squares
label(a, 110, 4.95, "register of 6401 qubits", color=BLUE_DARK, ha="left", va="center")
xlabel(a, "Input qubits per time step", "k")
ylabel(a, "Rate", r"(\log_2W)/k")
panel(a, "a", "Fresh qubits set the limit", r"any $n$")

# ------------------------------------------------------------------------------------------- b: size versus supply
m = np.linspace(4, 70, 200)                                  # retained qubits n - k
size = m * log10(1 / (1 - q)) + log10(log(1 / eps))         # log10 of the size limit
TOPB = 62
b.fill_between(m, size, 1e3, color=RED_FILL, lw=0, zorder=0.5)
b.plot(m, size, color=RED, lw=1.6, zorder=3)
KS = (1, 5, 13)
shades = dict(zip(KS, blues(3)))
XR = 1.6e4
for kk in KS:
    rows = sorted((r for r in CM["finite_q09"] if r["k"] == kk and r["N"] >= 9), key=lambda r: r["N"])
    b.plot([r["N"] for r in rows], [log10(r["W"]) for r in rows], "o-", ms=3.8, lw=1.3, color=shades[kk],
           mec=darker(shades[kk], 0.6), mew=0.6, zorder=4)
    label(b, 8.4e3, log10(rows[-1]["W"]), r"$k=%d$" % kk, color=BLUE_DARK, ha="left", va="center")
    ceil = up[list(B["k"]).index(kk)] * log10(2)
    b.plot([2.3e3, 6.9e3], [ceil, ceil], color=RED, lw=1.6, zorder=4, solid_capstyle="butt")
    label(b, 8.4e3, ceil, r"$k=%d$" % kk, color=RED_DARK, ha="left", va="center")
b.set_xscale("log"); b.set_xlim(7, 3.6e4); b.set_ylim(0, TOPB)
b.set_xticks([10, 100, 1000, 10000]); b.set_yticks([0, 20, 40, 60])
b.set_yticklabels(["1", r"$10^{20}$", r"$10^{40}$", r"$10^{60}$"]); b.minorticks_off()
label(b, 8.0, 50, "too few\nqubits", color=RED_DARK, bold=True, ha="left", va="center", linespacing=1.1)
label(b, 1.9e3, up[12] * log10(2) + 1.8, "upper bounds\nfor any size", color=RED_DARK, ha="right", va="top",
      linespacing=1.1)
label(b, 600, 21, "algorithmic cooling", color=BLUE_DARK, ha="center", va="center")
xlabel(b, "Retained qubits", "n-k")
ylabel(b, "Memory depth", r"W(\varepsilon)")
panel(b, "b", "Size helps only up to a point")
save(fig, "fig3.pdf")
print("fig3: rate %.2f; upper bound / k at k = 1, 10, 1e6: %.1f, %.1f, %.2f; registers: %s" % (
    rate, up[0], up[9] / 10, up[-1] / 1e6, [round(log(r["W"]) / log(2) / r["k"], 2) for r in f]))
