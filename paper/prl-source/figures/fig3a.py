"""Fig. 3, panel a (matplotlib): the longest memory W_{q,k} versus the number k of input qubits at q = 0.9, eps = 0.01.
W_{q,k} lies in the hatched band.  Red curve: explicit upper bound for every size n; above it, no reservoir remembers.
Blue curve: memory depth guaranteed by algorithmic-cooling reservoirs with 6401 register qubits; everything below it is
attainable.  The boxes give the form of the best bounds at large k (Theorem 1).  The two bars mark the ranges of W_{q,2}
and W_{q,5}, the limits of the reservoirs A, B (k = 2) and C (k = 5) of panel b; they do not overlap.
Reads ../sim/exact_rate.json and ../sim/collective_memory.json.

Geometry (inches): the panel is 2.756 wide (the left 7.00 cm of the 7.05 in figure) and as high as the figure (HCM);
the x axis sits at the height of the time axis of panel b (YCM), and the title and the axis label share their baselines
with panel b; fig3.tex places this PDF at the top left of the figure."""
import json
import sys
from math import log10
sys.path.insert(0, ".")
from figstyle import *
import matplotlib.patheffects as pe
setup()

HCM, YCM = 5.62, 1.12                       # figure height and height of the axes origin, as in fig3.tex
W, H = 7.00 / 2.54, HCM / 2.54
X0, Y0 = 0.60, YCM / 2.54
AW, AH = W - X0 - 0.19, H - 0.22 - Y0
B = json.load(open("../sim/exact_rate.json"))["bounds"]["0.9"]
C = json.load(open("../sim/collective_memory.json"))["finite_q09"]
KMAX = 10
k = np.arange(1, KMAX + 1)
up = np.array([B["log2_ceiling"][B["k"].index(int(i))] for i in k]) * log10(2)
reg = {r["k"]: log10(r["W"]) for r in C if r["N"] == 6401}
lo = np.array([reg[int(i)] for i in k])
BOT, TOP = 0.0, 52.0                        # all heights are log10 of the memory depth

fig = figure(W, H)
ax = add_axes(fig, X0, Y0, AW, AH)
ax.set_xlim(1, KMAX); ax.set_ylim(BOT, TOP)
ax.fill_between(k, up, TOP, color=RED_FILL, lw=0, zorder=0)
ax.fill_between(k, BOT, lo, color=BLUE_FILL, lw=0, zorder=0)
ax.fill_between(k, lo, up, facecolor="none", edgecolor="#C8C8C8", hatch="/////", lw=0, zorder=0)
ax.plot(k, up, color=RED, lw=1.6, zorder=3, solid_capstyle="butt")
ax.plot(k, lo, color=BLUE, lw=1.6, zorder=3, solid_capstyle="butt")


def along(f, x, s, color, side=+1, gap=5.4):
    """Label s set along the curve, centred at x, above (side = +1) or below (-1) it; gap in pt to the text's centre."""
    g = lambda v: np.interp(v, k, f)
    p1, p0, p2 = ax.transData.transform([(x - 0.5, g(x - 0.5)), (x, g(x)), (x + 0.5, g(x + 0.5))])
    a = np.arctan2(p2[1] - p1[1], p2[0] - p1[0])
    xq, yq = ax.transData.inverted().transform(p0 + side * gap * fig.dpi / 72 * np.array([-np.sin(a), np.cos(a)]))
    return label(ax, xq, yq, s, color=color, rotation=np.degrees(a), rotation_mode="anchor", ha="center",
                 va="center_baseline", zorder=5)


along(up, 7.3, "upper bound", RED_DARK, side=+1)
along(lo, 8.45, "lower bound", BLUE_DARK, side=-1, gap=5.0)
label(ax, 8.15, 31.4, r"$W_{q,k}$", ha="center", va="center", zorder=5,
      bbox=dict(boxstyle="round,pad=0.12,rounding_size=0.15", fc="white", ec="none"))
label(ax, 1.25, TOP - 2.0, "no reservoir remembers\nthis long", color=RED_DARK, bold=True, ha="left", va="top",
      zorder=5, linespacing=1.15)
label(ax, KMAX - 0.2, 0.6, "attainable with\n" + r"$\bm k$ input qubits", color=BLUE_DARK, bold=True, ha="right",
      va="bottom", zorder=5, linespacing=1.15)


def box(s, xy, xytext, color, relpos=(0.5, 0.5)):
    """Formula in a white box with a drop shadow and an arrow to the curve (style of the legend boxes)."""
    t = ax.annotate(s, xy=xy, xytext=xytext, color=color, fontsize=FS, ha="center", va="center", zorder=7,
                    bbox=dict(boxstyle="round,pad=0.30,rounding_size=0.18", fc="white", ec=INK, lw=0.8),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.75, shrinkA=0, shrinkB=1.2, mutation_scale=6.5,
                                    relpos=relpos))
    t.get_bbox_patch().set_path_effects([pe.SimplePatchShadow(offset=(1.2, -1.2), shadow_rgbFace="#B5B5B5",
                                                              alpha=1.0), pe.Normal()])


box(r"\raisebox{-1.5pt}{$2^{\Lambda k+O(\sqrt k)}$}", (4.0, np.interp(4.0, k, up)), (3.2, 35.9), RED_DARK)
box(r"\raisebox{-1.5pt}{$2^{\Lambda k-O(\log k)}$}", (6.95, np.interp(6.95, k, lo)), (8.17, 12.3), BLUE_DARK, relpos=(0.14, 1.0))

# the ranges of W_{q,2} and W_{q,5}
for kk, names, col, dark in ((2, r"\textbf{A}, \textbf{B}", INK, INK), (5, r"\textbf{C}", PURPLE, PURPLE_DARK)):
    y0, y1 = lo[kk - 1], up[kk - 1]
    ax.plot([kk, kk], [y0, y1], color=col, lw=1.5, zorder=8, solid_capstyle="butt")
    for y in (y0, y1):
        ax.plot([kk - 0.16, kk + 0.16], [y, y], color=col, lw=1.5, zorder=8, solid_capstyle="butt")
    label(ax, kk - 0.05, y1 + 1.3, names, color=dark, ha="right" if kk == 5 else "center", va="bottom", zorder=9)
    label(ax, kk + 0.12, y0 - 1.2, r"$W_{q,%d}$" % kk, color=dark, ha="left", va="top", zorder=9)

ax.minorticks_off(); ax.grid(False)
ax.set_xticks(k); ax.set_yticks([0, 20, 40])
ax.set_yticklabels(["1", r"$10^{20}$", r"$10^{40}$"])
ax.set_ylabel(r"\textbf{Longest memory}", labelpad=3)
fig.text((X0 + AW / 2) / W, (0.25 / 2.54) / H, r"\textbf{Input qubits per time step}\quad $k$", fontsize=FS,
         ha="center", va="baseline")
fig.text(0.0, (H - 10.4 / 72) / H, r"\textbf{a}\enspace Exponential in input qubits", fontsize=FS, ha="left",
         va="baseline")
fig.text((X0 + AW) / W, (H - 10.4 / 72) / H, r"maximum over $n$", fontsize=FS, ha="right", va="baseline")
save(fig, "fig3a.pdf")
assert lo[4] > up[1]                        # so the limit for k = 5 is higher than that for k = 2
# the reservoirs of panel b (n, k) are large enough that the size limit, Eq. (4), is weaker than the bound from k
size = {(n, i): (n - i) + log10(np.log(100)) for n, i in ((100, 2), (36, 2), (36, 5))}
assert all(v > up[i - 1] for (n, i), v in size.items()), size
print("fig3a: log10 of the bounds at k = 2: %.2f to %.2f; at k = 5: %.2f to %.2f; size limits %s" % (
    lo[1], up[1], lo[4], up[4], {key: round(v, 1) for key, v in size.items()}))
