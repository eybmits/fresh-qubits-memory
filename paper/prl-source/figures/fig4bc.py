"""Fig. 4, panels b, c: memory depth of the constructions that attain the limit (b) and of standard reservoirs (c)
(q = 0.9, eps = 0.01). Panel a (circuit of the error-correcting reservoir) is drawn in fig4.tex.
Panel c, versus the number n of all qubits, at k = 1 (filled) and k = 2 (open): Ising and Haar reservoirs, an idle qubit, and
algorithmic-cooling reservoirs (blue squares: exact echo states of two histories, a lower bound on the memory depth).
Panel b, versus the number k of input qubits: the algorithmic-cooling reservoir (dark blue: the rigorous bound of a register of
N = 6401 bits from the worst-case chain of ../sim/collective_memory.py, and the analytic bound of the Supplement,
broken line), the error-correcting reservoir (blue: exact, and its analytic bound, broken line), and the same copies
without repair: their r = k - 2 copies are written once and then only decay, and even the best readout of all r
copies (exact trace distance) keeps the bit for only 43 to 53 time steps; the region at or below these memory depths
is shaded grey.
Colours: constructions and their lower bounds in blues (attain the limit), standard reservoirs in greys (Ising dark,
Haar light), the idle qubit as a dashed reference line."""
import sys, json; sys.path.insert(0, ".")
from figstyle import *
import numpy as np
from math import log, comb
from fractions import Fraction
setup()
R = json.load(open("../sim/results_main.json"))
CM = json.load(open("../sim/collective_memory.json"))
q, eps = 0.9, 1e-2
alpha = -0.5 * log(1 - q * q)
W_idle = 43  # = 1 + max{l : q^(l+1) > eps}: a single qubit that holds the input without repair


def get(model, n, k):
    for e in R:
        if e["model"] == model and e["n"] == n and e["k"] == k:
            return e


def td_copies(r, s):
    """Trace distance between r copies of (I + sZ)/2 and r copies of (I - sZ)/2: the best readout of r unrepaired
    copies whose bias has decayed to s."""
    a, b = (1 + s) / 2, (1 - s) / 2
    return 0.5 * sum(comb(r, j) * abs(a ** j * b ** (r - j) - b ** j * a ** (r - j)) for j in range(r + 1))


def W_norepair(r):
    """Memory depth of r unrepaired copies, with the convention of the error-correcting reservoir (exact, continuous
    in t): td_copies(r, q^(t+1)) = eps. For r = 1 this is ln(q/eps)/(-ln q), the value of both reservoirs at k = 3."""
    lo, hi = 0.0, 500.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if td_copies(r, q ** (mid + 1)) > eps else (lo, mid)
    return lo


def p_r(r):
    p = Fraction(1, 20)
    return sum(Fraction(comb(r, j)) * p ** j * (1 - p) ** (r - j) for j in range(r // 2 + 1, r + 1))


STY = {"ising": dict(color=ISING, mk="D", ms=4.3, name="Ising"),
       "haar": dict(color=HAAR, mk="^", ms=4.8, name="Haar")}
IDLE = dict(color=INK, lw=1.0, ls=(0, (4, 2.5)))

fig = figure(4.40, 2.05)
b, c = even_row(fig, 2, left=0.45, right=0.06, gap=0.60)

# ---------------------------------------------------------------- b: memory depth versus input qubits
YLO, YHI = 10 ** -2.8, 10.0 ** 42          # 1e0 .. 1e40 labelled; below 1e0 only the grey band (room for its label)
b.set_yscale("log"); b.set_xlim(0, 16); b.set_ylim(YLO, YHI)
b.set_xticks([1, 3, 5, 7, 9, 11, 13, 15]); b.set_yticks([1, 1e10, 1e20, 1e30, 1e40]); b.minorticks_off()
kr = np.arange(3, 16, 2)
Wrep = [log(q / eps) / -log(1 - 2 * float(p_r(k - 2))) for k in kr]      # exact, single-qubit readout
k0 = 2 + log(4) / alpha                                                   # the bound applies for r = k - 2 >= ln 4/alpha
lb = lambda x: np.exp(alpha * (x - 2)) / 4 * log(q / eps)
kk = np.linspace(k0, 15.6, 100)
b.plot(kk, lb(kk), color=BLUE, lw=1.1, ls=(0, (1.6, 1.4)), zorder=2)
Wnr = [W_norepair(k - 2) for k in kr]                                    # the same copies, without repair
# grey: the region at or below the copies without repair (flat beyond the first and the last point)
xg = np.linspace(0, 16, 300)
b.fill_between(xg, 1e-6, np.exp(np.interp(xg, kr, np.log(Wnr))), color=GREY_FILL, lw=0, zorder=0.4)
b.plot(kr, Wnr, color=GREY, lw=1.0, zorder=2)
b.plot(kr, Wnr, "o", ms=4.0, mfc="white", mec=GREY_DARK, mew=0.8, zorder=3)
b.plot(kr, Wrep, color=BLUE_LIGHT, lw=1.0, zorder=2)
b.plot(kr, Wrep, "o", ms=4.6, color=BLUE, mec=BLUE_DARK, mew=0.7, zorder=4)
# algorithmic-cooling reservoir: rigorous bound of a register of N = 6401 bits, and the analytic bound (real k, for the eye)
f9 = sorted((r for r in CM["finite_q09"] if r["N"] == 6401), key=lambda r: r["k"])
kcm, Wcm = [r["k"] for r in f9], [r["W"] for r in f9]
tc = CM["theorem_curve"]["0.9"]
kt, Wt = np.array(tc["k"]), 10 ** np.array(tc["log10W"])
mt = kt <= 15.6
b.plot(kt[mt], Wt[mt], color=BLUE_DARK, lw=1.1, ls=(0, (4, 2.2)), zorder=2)
b.plot(kcm, Wcm, color=BLUE_DARK, lw=1.0, zorder=3)
b.plot(kcm, Wcm, "s", ms=4.0, color=BLUE_DARK, mec=darker(BLUE_DARK, 0.6), mew=0.7, zorder=5)
fig.draw_without_rendering()


def along(f, x, s, color, side=+1, gap=5.0):
    """Label s parallel to the curve y = f(x) (log y), centred at x, gap pt to one side (+1 above, -1 below)."""
    p1, p0, p2 = b.transData.transform([(x - 0.3, f(x - 0.3)), (x, f(x)), (x + 0.3, f(x + 0.3))])
    a = np.arctan2(p2[1] - p1[1], p2[0] - p1[0])
    d = side * gap * fig.dpi / 72
    xq, yq = b.transData.inverted().transform(p0 + d * np.array([-np.sin(a), np.cos(a)]))
    return label(b, xq, yq, s, color=color, rotation=np.degrees(a), rotation_mode="anchor", ha="center",
                 va="center_baseline", zorder=6)


fcm = lambda x: np.exp(np.interp(x, kcm, np.log(Wcm)))
ftc = lambda x: np.exp(np.interp(x, kt, np.log(Wt)))
along(fcm, 7.6, "algorithmic cooling", BLUE_DARK, side=+1, gap=8.0)
along(ftc, 9.6, "analytic bound", BLUE_DARK, side=-1, gap=8.5)
label(b, 15.75, 10 ** 8.0, "error-correcting", color=BLUE, ha="right", va="bottom")
label(b, 15.75, 10 ** -1.05, "without repair", color=GREY_DARK, ha="right", va="center")
xlabel(b, "Input qubits", "k")
ylabel(b, "Memory depth", r"W(\varepsilon)")
panel(b, "b", "Gain from input qubits", r"$q=0.9$")

# ---------------------------------------------------------------- c: reservoirs of the same size with the same k
c.set_yscale("log"); c.set_xlim(2.5, 10.9); c.set_ylim(1.8, 1.3e4)
c.axhline(W_idle, zorder=1, **IDLE)
label(c, 2.7, W_idle * 1.12, "idle qubit", ha="left", va="bottom")
for model, k, filled in (("ising", 1, True), ("ising", 2, False), ("haar", 1, True), ("haar", 2, False)):
    st = STY[model]
    ns = [n for n in sorted(e["n"] for e in R if e["model"] == model and e["k"] == k) if n >= k + 2]
    mu = np.array([np.mean(get(model, n, k)["W"]) for n in ns])
    sd = np.array([np.std(get(model, n, k)["W"]) for n in ns])
    x = np.array(ns) + (-0.1 if k == 1 else 0.1)
    c.errorbar(x, mu, yerr=sd, fmt=st["mk"], ms=st["ms"], color=st["color"],
               mfc=st["color"] if filled else "white", mec=darker(st["color"], 0.6), mew=0.8,
               ecolor=darker(st["color"], 0.7), elinewidth=0.8, zorder=3)
for k, filled in ((1, True), (2, False)):
    rows = [r for r in CM["exact"] if r["k"] == k and r["n"] <= 9]
    c.plot([r["n"] for r in rows], [r["W"] for r in rows], "s-", ms=4.4, lw=1.0, color=BLUE_DARK,
           mfc=BLUE_DARK if filled else "white", mec=darker(BLUE_DARK, 0.6), mew=0.8, zorder=4)
    c.plot([], [], "s", ms=4.4, color=GREY, mfc=GREY if filled else "white", mec=GREY_DARK, mew=0.8, label=r"$k=%d$" % k)
c.set_xticks(range(3, 10)); c.set_yticks([10, 100, 1000, 10000]); c.minorticks_off()
label(c, 2.7, 2.6e3, "algorithmic\ncooling", color=BLUE_DARK, ha="left", va="center", linespacing=1.1)
label(c, 9.5, 15, "Ising", color=GREY_DARK, ha="left", va="center")
label(c, 9.5, 3.5, "Haar", color=GREY_DARK, ha="left", va="center")
legend(c, loc="lower right", bbox_to_anchor=(1.0, 0.385), ncol=2, handlelength=0.8, handletextpad=0.35, columnspacing=0.9,
       borderpad=0.3, borderaxespad=0.35)
xlabel(c, "Reservoir size", "n")
ylabel(c, "Memory depth", r"W(\varepsilon)")
panel(c, "c", "Same size, same $k$", r"$\varepsilon=0.01$")
save(fig, "fig4bc.pdf")
print("Wrep:", dict(zip(kr.tolist(), [round(w, 1) for w in Wrep])), "k0 = %.2f" % k0)
print("algorithmic-cooling reservoir, N = 6401:", {k: "%.3g" % w for k, w in zip(kcm, Wcm)})
print("without repair:", dict(zip(kr.tolist(), [round(w, 1) for w in Wnr])))
W_int = lambda r: 1 + max(l for l in range(400) if td_copies(r, q ** (l + 1)) > eps)   # integer convention, as W_idle
print("without repair, integer memory depth (quoted in the text):", {k: W_int(k - 2) for k in kr.tolist()})
