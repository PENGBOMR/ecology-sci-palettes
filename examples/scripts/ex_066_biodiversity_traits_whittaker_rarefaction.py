"""Example 066: 五类森林生境木本植物多度排序与稀疏外推 (A16 - 物种多度曲线与稀疏外推)."""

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

CODE = "066"
SEED = 14706
STUDY_ZH = '五类森林生境木本植物多度排序与稀疏外推'
STUDY_EN = 'Whittaker rank-abundance and rarefaction-extrapolation curves across five forest types'
SCRIPT_NAME = "ex_066_biodiversity_traits_whittaker_rarefaction.py"
OUT_REL = "examples/figures/theme_07_biodiversity_traits/ex_066_biodiversity_traits_whittaker_rarefaction.png"
SPEC = {'groups': ['Tropical', 'Subtrop.', 'Temp-Dec', 'Boreal', 'Alpine'],
 'rar_xl': 'Sampled stems (n)',
 'rar_yl': 'Species richness'}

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

    ax = fig.add_axes([0.075, 0.165, 0.445, 0.595])
    ranks = np.arange(1, 36)
    groups = spec["groups"]
    decays = [0.095, 0.125, 0.155, 0.19, 0.235]
    for i, gname in enumerate(groups):
        abund = np.exp(-decays[i] * ranks) * (1.0 + rng.normal(0, 0.06, len(ranks)))
        abund = np.clip(abund / abund.sum() * 100.0, 0.015, None)
        c = colors[i % len(colors)]
        ax.plot(ranks, abund, color=c, lw=1.55, marker="o", markersize=2.6, label=gname)
    ax.set_yscale("log")
    ax.set_xlim(0.5, 36)
    ax.set_xlabel("Species rank", fontsize=7.8)
    ax.set_ylabel("Relative abundance (%)", fontsize=7.8)
    ax.legend(loc="upper right", frameon=False, fontsize=6.6)
    style_ax(ax)
    
    axb = fig.add_axes([0.605, 0.165, 0.345, 0.595])
    n_obs = 24
    s1 = np.linspace(1, n_obs, 35)
    s2 = np.linspace(n_obs, 48, 35)
    specs = [(88, 0.075), (72, 0.082), (56, 0.090), (41, 0.098), (29, 0.105)]
    for i, gname in enumerate(groups):
        A, k = specs[i]
        y1 = A * (1 - np.exp(-k * s1))
        y2 = A * (1 - np.exp(-k * s2))
        ci2 = 1.6 + 0.07 * y2
        c = colors[i % len(colors)]
        axb.plot(s1, y1, color=c, lw=1.55, label=gname)
        axb.plot(s2, y2, color=c, lw=1.45, ls="--")
        axb.fill_between(s2, y2 - ci2, y2 + ci2, color=to_rgba(c, 0.16))
        axb.scatter([n_obs], [y1[-1]], s=20, color=c, edgecolors="white", lw=0.4, zorder=5)
    axb.set_xlim(0, 50)
    axb.set_xlabel(spec["rar_xl"], fontsize=7.6)
    axb.set_ylabel(spec["rar_yl"], fontsize=7.6)
    axb.legend(loc="upper left", frameon=False, fontsize=6.2, ncol=2, columnspacing=0.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Whittaker rank-abundance curves", colors[0])
    draw_badge(fig, 0.618, "b", "Rarefaction (solid) & extrapolation (dashed)", colors[0])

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
