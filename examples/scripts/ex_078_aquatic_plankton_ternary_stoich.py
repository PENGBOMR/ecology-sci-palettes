"""Example 078: 水体颗粒有机物氮磷硅三元 Redfield 偏离图 (A03 - 三元化学计量相图)."""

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

CODE = "078"
SEED = 15198
STUDY_ZH = '水体颗粒有机物氮磷硅三元 Redfield 偏离图'
STUDY_EN = 'Ternary N-P-Si stoichiometry of marine particulate matter across water masses'
SCRIPT_NAME = "ex_078_aquatic_plankton_ternary_stoich.py"
OUT_REL = "examples/figures/theme_08_aquatic_plankton/ex_078_aquatic_plankton_ternary_stoich.png"
SPEC = {'verts': ['N (scaled)', 'P (scaled)', 'Si (scaled)'],
 'groups': ['Upwelling', 'Shelf', 'Estuary', 'Gyre', 'Deep'],
 'ratio_yl': 'log(N:P ratio)'}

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

    ax = fig.add_axes([0.055, 0.130, 0.485, 0.645])
    ax.set_aspect("equal")
    ax.axis("off")
    h_tri = np.sqrt(3.0) / 2.0
    def t2c(a, b, c):
        return b + 0.5 * c, h_tri * c
    
    # Grid lines at 20, 40, 60, 80%
    for f in [0.2, 0.4, 0.6, 0.8]:
        x1, y1 = t2c(1 - f, f, 0); x2, y2 = t2c(0, f, 1 - f)
        ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, ls="--")
        x1, y1 = t2c(f, 1 - f, 0); x2, y2 = t2c(f, 0, 1 - f)
        ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, ls="--")
        x1, y1 = t2c(1 - f, 0, f); x2, y2 = t2c(0, 1 - f, f)
        ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, ls="--")
        ax.text(f, -0.04, f"{int(f*100)}", ha="center", va="top", fontsize=6.4, color="#64748B")
        lx, ly = t2c(1 - f, 0, f)
        ax.text(lx - 0.03, ly + 0.01, f"{int(f*100)}", ha="right", va="center", fontsize=6.4, color="#64748B")
        rx, ry = t2c(0, 1 - f, f)
        ax.text(rx + 0.03, ry + 0.01, f"{int((1-f)*100)}", ha="left", va="center", fontsize=6.4, color="#64748B")
    
    ax.plot([0, 1, 0.5, 0], [0, 0, h_tri, 0], color="#334155", lw=1.25)
    v = spec["verts"]
    ax.text(-0.04, -0.06, v[0], ha="right", va="top", fontsize=8.4, fontweight="bold", color="#1F2937")
    ax.text(1.04, -0.06, v[1], ha="left", va="top", fontsize=8.4, fontweight="bold", color="#1F2937")
    ax.text(0.50, h_tri + 0.045, v[2], ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#1F2937")
    
    groups = spec["groups"]
    alphas = [[6, 2, 2], [2.5, 5.5, 2.2], [2.5, 2.4, 5.4], [4, 4, 2.5], [3.2, 3.2, 3.8]]
    ratio_data = []
    for gi, gname in enumerate(groups):
        pts = rng.dirichlet(alphas[gi % len(alphas)], size=36)
        xs, ys = t2c(pts[:, 0], pts[:, 1], pts[:, 2])
        c = colors[gi % len(colors)]
        ax.scatter(xs, ys, s=16, color=c, alpha=0.72, edgecolors="white", lw=0.35, label=gname, zorder=3)
        ax.scatter([xs.mean()], [ys.mean()], s=78, color=c, marker="D", edgecolors="#1F2937", lw=0.8, zorder=5)
        ratio_data.append(np.log((pts[:, 1] + 0.04) / (pts[:, 2] + 0.04)))
    ax.set_xlim(-0.20, 1.20)
    ax.set_ylim(-0.14, h_tri + 0.14)
    ax.legend(loc="upper right", frameon=False, fontsize=6.9, bbox_to_anchor=(1.04, 0.98))
    
    axb = fig.add_axes([0.625, 0.165, 0.325, 0.595])
    bp = axb.boxplot(ratio_data, patch_artist=True, widths=0.52, showfliers=False,
                     medianprops=dict(color="#111827", lw=1.3),
                     whiskerprops=dict(color="#475569", lw=0.9),
                     capprops=dict(color="#475569", lw=0.9))
    for i, patch in enumerate(bp["boxes"]):
        c = colors[i % len(colors)]
        patch.set_facecolor(to_rgba(c, 0.48))
        patch.set_edgecolor(c)
        patch.set_linewidth(1.1)
        xj = rng.normal(i + 1, 0.09, len(ratio_data[i]))
        axb.scatter(xj, ratio_data[i], s=9, color=c, alpha=0.58, edgecolors="none", zorder=2)
    axb.axhline(0, color="#64748B", ls="--", lw=0.8)
    axb.set_xticks(np.arange(1, len(groups) + 1))
    axb.set_xticklabels(groups, fontsize=6.9, rotation=16)
    axb.set_ylabel(spec["ratio_yl"], fontsize=7.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Ternary compositional phase space", colors[0])
    draw_badge(fig, 0.618, "b", "Log stoichiometric ratio across groups", colors[0])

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
