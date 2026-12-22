"""Fig. 5, panel c (End Matter, matplotlib): memory depth of the noisy-gate memory of Theorem 2 versus the number of fresh qubits
per step, for four noise strengths.  Panels a and b are drawn in fig5.tex.
Reads ../sim/noisy_gates.json (exact sampling of the noisy circuit, see ../sim/noisy_gates.py); for every k and 1 - q,
the largest memory depth of all register sizes with n <= 160.  Error bars: one standard error (smaller than the
symbols).  Short lines at the left edge: an idle qubit under the same noise."""
import json
import sys
from math import log
sys.path.insert(0, ".")
from figstyle import *
setup()
D = json.load(open("../sim/noisy_gates.json"))
eps = D["meta"]["eps"]
fig = figure(2.26, 2.10)
ax = add_axes(fig, 0.50, 0.40, 2.26 - 0.50 - 0.08, 2.10 - 0.40 - 0.20)
nus = sorted({r["nu"] for r in D["runs"]}, reverse=True)
for nu, col in zip(nus, blues(len(nus))):
    best = {}
    for r in D["runs"]:
        if r["nu"] == nu and (r["k"] not in best or r["W"] > best[r["k"]]["W"]):
            best[r["k"]] = r
    k = np.array(sorted(best))
    W = np.array([best[i]["W"] for i in k])
    err = np.array([best[i]["W"] * best[i]["rel_err"] for i in k])
    ax.errorbar(k, W, yerr=err, fmt="o-", ms=4.4, lw=1.3, color=col, mec="white", mew=0.5, ecolor=darker(col, 0.7),
                elinewidth=0.8, zorder=3)
    ax.plot([0.25, 0.62], [log(1 / eps) / -log(1 - nu)] * 2, color=col, lw=1.8, solid_capstyle="butt", zorder=3)
    label(ax, k[-1] + (0.0 if nu == 0.004 else 0.22), W[-1] * (1.9 if nu == 0.004 else 1.35),
          (r"$1-q=%g$" if nu == 0.001 else r"$%g$") % nu, ha="right" if nu == 0.004 else "left",
          va="bottom" if nu == 0.004 else "center")
label(ax, 1.15, 1.45e3, "idle qubit", ha="left", va="center")
ax.set_yscale("log"); ax.set_xlim(0.25, 7.6); ax.set_ylim(6e2, 1.6e8)
ax.set_xticks(range(1, 8)); ax.set_yticks([1e3, 1e4, 1e5, 1e6, 1e7, 1e8]); ax.minorticks_off()
xlabel(ax, "Fresh qubits per layer", "k")
ylabel(ax, "Memory depth", r"W(\varepsilon)")
panel(ax, "c", "Simulation")
save(fig, "fig5c.pdf")
print("fig5c:", {nu: max(r["W"] for r in D["runs"] if r["nu"] == nu) for nu in nus})
