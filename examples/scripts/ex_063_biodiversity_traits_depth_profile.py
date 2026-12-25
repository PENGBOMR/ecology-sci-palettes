"""Example 063: 山地森林群落叶氮与根氮垂直分层剖面特征 (A13 - 垂直剖面与分层储量占比)."""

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

CODE = "063"
SEED = 14583
STUDY_ZH = '山地森林群落叶氮与根氮垂直分层剖面特征'
STUDY_EN = 'Vertical canopy and root trait stratification across five mountain forest belts'
SCRIPT_NAME = "ex_063_biodiversity_traits_depth_profile.py"
OUT_REL = "examples/figures/theme_07_biodiversity_traits/ex_063_biodiversity_traits_depth_profile.png"
SPEC = {'groups': ['Valley', 'Foothill', 'Montane', 'Subalp', 'Treeline'],
 'xl': 'Leaf N (mg g$^{-1}$)',
 'yl': 'Canopy depth (%)',
 'stack_cats': ['Top', 'Upper', 'Mid', 'Lower']}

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

    ax = fig.add_axes([0.085, 0.165, 0.455, 0.595])
    depths = np.linspace(0, 100, 35)
    groups = spec["groups"]
    for i, gname in enumerate(groups):
        base = 42.0 - 5.5 * i
        val = 6.0 + base * np.exp(-depths / (26.0 + 7.5 * i)) + 1.5 * np.sin(depths / 14.0 + i)
        se = 1.2 + 0.06 * val
        c = colors[i % len(colors)]
        ax.fill_betweenx(depths, val - se, val + se, color=to_rgba(c, 0.16))
        ax.plot(val, depths, color=c, lw=1.6, label=gname)
    ax.invert_yaxis()
    ax.set_ylim(102, -2)
    ax.set_xlabel(spec["xl"], fontsize=7.8)
    ax.set_ylabel(spec["yl"], fontsize=7.8)
    ax.legend(loc="lower right", frameon=False, fontsize=6.6)
    style_ax(ax)
    
    axb = fig.add_axes([0.625, 0.165, 0.325, 0.595])
    cats = spec["stack_cats"]
    n_g = len(groups)
    props = np.zeros((n_g, len(cats)))
    for i in range(n_g):
        raw = np.array([48 - 5 * i, 26 + 1 * i, 16 + 2 * i, 10 + 2 * i], dtype=float)
        props[i] = raw / raw.sum() * 100.0
    x = np.arange(n_g)
    bottom = np.zeros(n_g)
    for j, cname in enumerate(cats):
        c = colors[j % len(colors)]
        axb.bar(x, props[:, j], bottom=bottom, width=0.62, color=c, edgecolor="white", lw=0.6, label=cname)
        bottom += props[:, j]
    axb.set_xticks(x)
    axb.set_xticklabels(groups, fontsize=6.9, rotation=14)
    axb.set_ylim(0, 112)
    axb.set_ylabel("Stratum share (%)", fontsize=7.8)
    axb.legend(loc="upper center", ncol=4, frameon=False, fontsize=6.0, columnspacing=0.65)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Vertical profiles (± SE ribbon)", colors[0])
    draw_badge(fig, 0.618, "b", "100% stacked stratum proportion", colors[0])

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
