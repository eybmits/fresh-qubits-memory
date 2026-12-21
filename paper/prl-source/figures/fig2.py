"""Fig. 2 of the Letter: what fresh qubits and size can buy.
  a  log2 W / k versus k at q = 0.9: explicit upper and lower bounds converge to the exact rate; squares: rigorous
     lower bounds of the collective memory with a register of 6401 qubits
  b  per fresh qubit and versus the noise 1 - q: doublings of the longest memory (exact rate), bits held about the
     past (information cap), doublings reached by repaired copies
  c  memory depth versus the number of retained qubits: collective memories (rigorous lower bounds), the size limit
     (shaded: excluded), and the upper bound at each k (red marks)
Reads ../sim/exact_rate.json and ../sim/collective_memory.json. Colours as in figstyle.py: blue = memories and lower
bounds, red = upper bounds, purple = information about the input, black dashed = exact rate."""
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

fig = figure(TEXTWIDTH, 2.10)
a, b, c = even_row(fig, 3, left=0.40, right=0.08, gap=0.58, bottom=0.40, top=0.20)

# ------------------------------------------------------------------------------------------- a: rate versus k
a.fill_between(k, np.where(np.isnan(lo), 0, lo) / k, up / k, color=GREY_FILL, lw=0, zorder=0.5)
a.axhline(rate, zorder=2, **EXACT)
a.plot(k, up / k, color=RED, lw=1.5, zorder=3)
a.plot(k, lo / k, color=BLUE, lw=1.5, zorder=3)
f = sorted((r for r in CM["finite_q09"] if r["N"] == 6401), key=lambda r: r["k"])
a.plot([r["k"] for r in f], [log(r["W"]) / log(2) / r["k"] for r in f], "s", ms=3.6, color=BLUE_DARK, mec="white",
       mew=0.5, zorder=4)
a.set_xscale("log"); a.set_xlim(1, 1e6); a.set_ylim(0, 36)
a.set_xticks([1, 1e2, 1e4, 1e6]); a.set_yticks([0, 10, 20, 30]); a.minorticks_off()
label(a, 5.5, 20.5, "upper bound", ha="left", va="center")
label(a, 110, 6.4, "lower bound", ha="left", va="center")
label(a, 8e5, rate + 0.9, r"exact rate $\Lambda(q^2)=%.1f$" % rate, ha="right", va="bottom")
a.plot(110, 28.3, "s", ms=3.6, color=BLUE_DARK, mec="white", mew=0.5, zorder=4)            # key of the squares
label(a, 210, 28.3, "collective memory,\n6401 qubits", ha="left", va="center", linespacing=1.05)
xlabel(a, "Fresh qubits per step", "k")
ylabel(a, "Doublings per qubit", r"\log_2W/k")
panel(a, "a", "How long", r"$q=0.9$")

# ------------------------------------------------------------------------------------------- b: laws versus noise
C = ER["rate_curve"]
nu = np.array(C["nu"])
b.plot(nu, C["rate"], color=INK, lw=1.5, zorder=4)
b.plot(nu, (1 - nu) ** 2 / (1 - (1 - nu) ** 2), color=PURPLE, lw=1.5, zorder=3)
b.plot(nu, C["copies"], color=BLUE, lw=1.5, zorder=3)
b.set_xscale("log"); b.set_yscale("log"); b.set_xlim(0.7, 1e-3); b.set_ylim(0.05, 8e3)
b.set_xticks([1e-1, 1e-2, 1e-3]); b.set_yticks([0.1, 1, 10, 100, 1000]); b.minorticks_off()
label(b, 0.012, 420, "doublings,\nexact rate", ha="right", va="center", linespacing=1.05)
label(b, 0.0066, 38, "bits held", ha="left", va="center")
label(b, 0.017, 0.85, "doublings,\nrepaired copies", ha="left", va="center", linespacing=1.05)
xlabel(b, "Noise per step", "1-q")
ylabel(b, "Per fresh qubit")
panel(b, "b", "Two laws")

# ------------------------------------------------------------------------------------------- c: size versus supply
m = np.linspace(4, 70, 200)                                  # retained qubits n - k
size = m * log10(1 / (1 - q)) + log10(log(1 / eps))         # log10 of the size limit
TOP = 62
c.fill_between(np.r_[m, 1e4], np.r_[size, 1e3], 1e3, where=np.r_[m, 1e4] <= 70, color=RED_FILL, lw=0, zorder=0.5)
c.plot(m, size, color=RED, lw=1.5, zorder=3)
KS = (4, 8, 13)
shades = dict(zip(KS, blues(3)))
for kk in KS:
    rows = sorted((r for r in CM["finite_q09"] if r["k"] == kk and r["N"] >= 9), key=lambda r: r["N"])
    c.plot([r["N"] for r in rows], [log10(r["W"]) for r in rows], "o-", ms=3.2, lw=1.2, color=shades[kk], mec="white",
           mew=0.4, zorder=4)
    label(c, 8.6e3, log10(rows[-1]["W"]), r"$%d$" % kk, color=BLUE_DARK, ha="left", va="center")
    ceil = up[list(B["k"]).index(kk)] * log10(2)
    c.plot([2.4e3, 7.2e3], [ceil, ceil], color=RED, lw=1.5, zorder=4, solid_capstyle="butt")
    label(c, 8.6e3, ceil, r"$k=13$" if kk == 13 else r"$%d$" % kk, color=RED_DARK, ha="left", va="center")
c.set_xscale("log"); c.set_xlim(7, 5.0e4); c.set_ylim(0, TOP)
c.set_xticks([10, 100, 1000, 10000]); c.set_yticks([0, 20, 40, 60])
c.set_yticklabels(["1", r"$10^{20}$", r"$10^{40}$", r"$10^{60}$"]); c.minorticks_off()
label(c, 7.8, 50, "too few\nqubits", color=RED_DARK, ha="left", va="center", linespacing=1.05)
label(c, 2.0e3, up[12] * log10(2), "supply limit", color=RED_DARK, ha="right", va="center")
label(c, 850, 8.2, "collective memory", color=BLUE_DARK, ha="center", va="center")
xlabel(c, "Retained qubits", "n-k")
ylabel(c, "Memory depth", r"W(\varepsilon)")
panel(c, "c", "Size versus supply", r"$q=0.9$")
save(fig, "fig2.pdf")
print("fig2: rate %.2f; upper bound / k at k = 1, 13, 1e6: %.1f, %.1f, %.2f" % (rate, up[0], up[12] / 13, up[-1] / 1e6))
