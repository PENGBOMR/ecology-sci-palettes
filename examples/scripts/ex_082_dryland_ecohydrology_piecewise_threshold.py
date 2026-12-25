"""Example 082: 年降水量对干旱区灌草格局逆转的分段阈值回归 (A07 - 分段阈值回归与 ΔAIC 剖面)."""

import os
import sys
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from matplotlib.colors import to_rgba

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from palettes.ecology_palettes import get_cmap, get_meta, get_palette  # noqa: E402

CODE = "082"
SEED = 15362
STUDY_ZH = '年降水量对干旱区灌草格局逆转的分段阈值回归'
STUDY_EN = 'Precipitation threshold driving woody-grass encroachment in dryland rangelands'
SCRIPT_NAME = "ex_082_dryland_ecohydrology_piecewise_threshold.py"
OUT_REL = "examples/figures/theme_09_dryland_ecohydrology/ex_082_dryland_ecohydrology_piecewise_threshold.png"
SPEC = {'xl': 'MAP (mm yr$^{-1}$)',
 'yl': 'Woody cover (%)',
 'tau': 265.0,
 'zones': ['Desert', 'Transition', 'Steppe']}

plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Noto Sans SC", "Microsoft YaHei"]
plt.rcParams["axes.edgecolor"] = "#374151"
plt.rcParams["axes.linewidth"] = 0.85
plt.rcParams["xtick.color"] = "#1F2937"
plt.rcParams["ytick.color"] = "#1F2937"
plt.rcParams["xtick.major.width"] = 0.72
plt.rcParams["ytick.major.width"] = 0.72


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.9, pad=2.0)
    ax.grid(False)


def draw_badge(fig, bx, letter, title_text, color):
    by, bw, bh = 0.800, 0.019, 0.044
    badge = FancyBboxPatch(
        (bx, by), bw, bh,
        boxstyle="round,pad=0.001,rounding_size=0.003",
        facecolor=color, edgecolor="none", transform=fig.transFigure, zorder=10
    )
    fig.patches.append(badge)
    fig.text(bx + bw / 2.0, by + bh / 2.0 - 0.001, letter, ha="center", va="center",
             fontsize=9.4, fontweight="bold", fontfamily="Arial", color="white", zorder=11)
    fig.text(bx + bw + 0.007, by + bh / 2.0, title_text, ha="left", va="center",
             fontsize=10.2, fontweight="bold", fontfamily="Times New Roman", color="#1F2937", zorder=11)


def setup_header(fig, meta):
    hax = fig.add_axes([0.035, 0.865, 0.930, 0.115])
    hax.set_xlim(0, 1); hax.set_ylim(0, 1); hax.axis("off")
    primary = meta["series"][0]
    hax.plot([0.0, 1.0], [0.96, 0.96], color=primary, lw=2.2, solid_capstyle="round")
    hax.text(0.002, 0.61, f"样例 {CODE} · {STUDY_ZH}", ha="left", va="center",
             fontsize=12.4, fontweight="bold", fontfamily="Noto Serif SC", color="#111827")
    hax.text(0.002, 0.18, f"{STUDY_EN}  |  {meta['theme_zh']}", ha="left", va="center",
             fontsize=7.9, fontfamily="Noto Sans SC", color="#4B5563")
    hax.text(0.998, 0.66, f"配色 {CODE} · {meta['zh_name']}（{meta['chord_type']}）",
             ha="right", va="center", fontsize=8.4, fontweight="bold",
             fontfamily="Noto Sans SC", color="#1F2937")
    swatches = meta["swatches"]
    ns = len(swatches)
    bar_x0, bar_x1 = 0.725, 0.998
    gap = 0.005
    sw_w = (bar_x1 - bar_x0 - (ns - 1) * gap) / ns
    for i, sw in enumerate(swatches):
        x0 = bar_x0 + i * (sw_w + gap)
        hax.add_patch(FancyBboxPatch(
            (x0, 0.11), sw_w, 0.30,
            boxstyle="round,pad=0.0,rounding_size=0.008",
            facecolor=sw["hex"], edgecolor="#CBD5E1", lw=0.7
        ))
    fig.lines.append(matplotlib.lines.Line2D(
        [0.035, 0.965], [0.858, 0.858], transform=fig.transFigure, color="#E5E7EB", lw=0.8
    ))


def main():
    meta = get_meta(CODE)
    colors = get_palette(CODE)
    cmap = get_cmap(CODE)
    rng = np.random.default_rng(SEED)
    spec = SPEC

    fig = plt.figure(figsize=(11.6, 5.0), dpi=165, facecolor="white")
    setup_header(fig, meta)

    ax = fig.add_axes([0.075, 0.165, 0.495, 0.595])
    tau = spec["tau"]
    x_lo, x_hi = tau * 0.25, tau * 2.15
    x = rng.uniform(x_lo, x_hi, 130)
    def seg(xx, t0):
        return np.where(xx <= t0, 1.2 + 0.85 * (xx - x_lo) / (t0 - x_lo),
                        2.05 - 1.15 * (np.maximum(xx - t0, 0.0) / (x_hi - t0)) ** 0.92)
    y = seg(x, tau) + rng.normal(0, 0.16, len(x))
    z_idx = np.where(x < tau * 0.88, 0, np.where(x > tau * 1.12, 2, 1))
    for zi, zlab in enumerate(spec["zones"]):
        m = z_idx == zi
        ax.scatter(x[m], y[m], s=18, color=colors[zi % len(colors)], alpha=0.80,
                   edgecolors="white", lw=0.35, label=zlab, zorder=3)
    xs = np.linspace(x_lo, x_hi, 200)
    ys = seg(xs, tau)
    ax.axvspan(tau * 0.92, tau * 1.08, color=to_rgba(colors[-1], 0.16), zorder=1)
    ax.axvline(tau, color=colors[-1], ls="--", lw=1.25, zorder=2)
    ax.fill_between(xs, ys - 0.11, ys + 0.11, color=to_rgba(colors[0], 0.18), zorder=2)
    ax.plot(xs, ys, color=colors[0], lw=1.8, zorder=4)
    ax.text(tau, float(y.max()) + 0.16,
            f"τ* = {tau:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=colors[-1])
    ax.set_ylim(float(y.min()) - 0.25, float(y.max()) + 0.42)
    ax.set_xlabel(spec["xl"], fontsize=7.8)
    ax.set_ylabel(spec["yl"], fontsize=7.8)
    ax.legend(loc="lower left", frameon=False, fontsize=6.8)
    style_ax(ax)
    
    axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
    cand = np.linspace(tau * 0.55, tau * 1.55, 60)
    daic = 42.0 * ((cand - tau) / (0.45 * tau)) ** 2 + 1.4 * np.abs(np.sin(8 * (cand - tau) / tau))
    axb.plot(cand, daic, color=colors[0], lw=1.6)
    axb.fill_between(cand, 0, daic, color=to_rgba(colors[1], 0.18))
    axb.axhline(2.0, color="#64748B", ls="--", lw=0.85, label="ΔAIC = 2")
    axb.axvline(tau, color=colors[-1], ls="--", lw=1.15)
    axb.set_xlabel(f"Candidate {spec['xl']}", fontsize=7.6)
    axb.set_ylabel("ΔAIC", fontsize=7.8)
    axb.set_ylim(0, float(daic.max()) * 1.12)
    axb.legend(loc="upper right", frameon=False, fontsize=6.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Broken-stick threshold regression", colors[0])
    draw_badge(fig, 0.618, "b", "ΔAIC profile for breakpoint τ*", colors[0])

    fig.text(
        0.5, 0.025,
        f"模拟生态学研究数据（仅供绘图与配色参考）  |  主序列：{'  '.join(colors)}  |  源码：examples/scripts/{SCRIPT_NAME}",
        ha="center", va="center", fontsize=7.2, fontfamily="Noto Sans SC", color="#64748B"
    )
    out_path = os.path.join(ROOT, OUT_REL)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fig.savefig(out_path, dpi=165, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
