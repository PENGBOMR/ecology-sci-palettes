"""Example 017: 凋落物添加与养分耦合驱动土壤激发效应 UpSet (A17 - UpSet 多因子组合与交互检验)."""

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

CODE = "017"
SEED = 12697
STUDY_ZH = '凋落物添加与养分耦合驱动土壤激发效应 UpSet'
STUDY_EN = 'UpSet matrix of multi-factor substrate and nutrient additions driving soil priming effect'
SCRIPT_NAME = "ex_017_soil_microbiome_upset_drivers.py"
OUT_REL = "examples/figures/theme_02_soil_microbiome/ex_017_soil_microbiome_upset_drivers.png"
SPEC = {'factors': ['Glucose', 'N add', 'P add', 'Warming'],
 'bar_yl': 'Priming (μg C g$^{-1}$)',
 'int_yl': 'Cumulative C loss'}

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

    ax_top = fig.add_axes([0.095, 0.395, 0.465, 0.365])
    ax_bot = fig.add_axes([0.095, 0.155, 0.465, 0.215])
    factors = spec["factors"]
    combos = [(0,), (1,), (2,), (3,), (0,1), (0,2), (1,2), (0,3), (1,3), (0,1,2)]
    vals = np.array([18, 15, 12, 9, 31, 24, 21, 19, 17, 42], dtype=float)
    vals = vals + rng.normal(0, 1.5, len(vals))
    errs = 1.4 + 0.06 * vals
    x = np.arange(len(combos))
    bcols = [colors[0] if len(c) == 3 else (colors[1] if len(c) == 2 else colors[2]) for c in combos]
    ax_top.bar(x, vals, width=0.62, color=bcols, edgecolor="white", yerr=errs,
               error_kw=dict(ecolor="#334155", lw=0.8, capsize=1.8))
    ax_top.set_xlim(-0.6, len(combos) - 0.4)
    ax_top.set_xticks([])
    ax_top.set_ylabel(spec["bar_yl"], fontsize=7.4)
    ax_top.set_ylim(0, float((vals + errs).max()) * 1.18)
    style_ax(ax_top)
    ax_top.spines["bottom"].set_visible(False)
    
    for fi in range(4):
        ax_bot.scatter(x, np.full_like(x, 3 - fi), s=44, color="#E2E8F0", zorder=1)
    for xi, cb in enumerate(combos):
        ys_act = [3 - fi for fi in cb]
        if len(ys_act) > 1:
            ax_bot.plot([xi, xi], [min(ys_act), max(ys_act)], color=colors[0], lw=1.8, zorder=2)
        ax_bot.scatter([xi] * len(ys_act), ys_act, s=46, color=colors[0], zorder=3)
    ax_bot.set_xlim(-0.6, len(combos) - 0.4)
    ax_bot.set_ylim(-0.6, 3.6)
    ax_bot.set_yticks([3, 2, 1, 0])
    ax_bot.set_yticklabels(factors, fontsize=7.4)
    ax_bot.set_xticks([])
    for sp in ax_bot.spines.values():
        sp.set_visible(False)
    ax_bot.tick_params(length=0)
    
    axb = fig.add_axes([0.655, 0.165, 0.295, 0.595])
    labs = ["2-way\nA+B", "2-way\nA+C", "2-way\nB+C", "3-way\nA+B+C"]
    obs = np.array([31, 24, 21, 42]) + rng.normal(0, 1.0, 4)
    exp = np.array([33, 29, 27, 45])
    xi = np.arange(4)
    w = 0.34
    axb.bar(xi - w/2, obs, w, color=colors[0], label="Observed", edgecolor="white")
    axb.bar(xi + w/2, exp, w, color=colors[-1], label="Additive exp.", edgecolor="white", alpha=0.85)
    axb.set_xticks(xi)
    axb.set_xticklabels(labs, fontsize=6.9)
    axb.set_ylim(0, 56)
    axb.set_ylabel(spec["int_yl"], fontsize=7.6)
    axb.legend(loc="upper left", frameon=False, fontsize=6.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "UpSet multi-factor combination effects", colors[0])
    draw_badge(fig, 0.618, "b", "Observed vs additive expectation", colors[0])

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
