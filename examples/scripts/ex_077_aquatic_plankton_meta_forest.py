"""Example 077: 增温与酸化对钙化浮游生物影响的 Meta 森林图 (A02 - Meta 分析森林图与漏斗图)."""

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

CODE = "077"
SEED = 15157
STUDY_ZH = '增温与酸化对钙化浮游生物影响的 Meta 森林图'
STUDY_EN = 'Meta-analysis forest plot of ocean warming and acidification on calcifying plankton'
SCRIPT_NAME = "ex_077_aquatic_plankton_meta_forest.py"
OUT_REL = "examples/figures/theme_08_aquatic_plankton/ex_077_aquatic_plankton_meta_forest.png"
SPEC = {'groups': ['Coccolith',
            'Foramin.',
            'Pteropod',
            'Diatom',
            'Dinoflag.',
            'Cyano',
            'Estuarine',
            'Coastal',
            'Open sea'],
 'xl': 'Effect size (lnRR)'}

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

    ax = fig.add_axes([0.135, 0.165, 0.440, 0.595])
    groups = spec["groups"]
    ng = len(groups)
    eff = rng.normal(0.18, 0.16, ng)
    eff[2] += 0.14
    eff[-1] -= 0.12
    se = rng.uniform(0.045, 0.11, ng)
    ks = rng.integers(14, 96, ng)
    ys = np.arange(1, ng + 1)
    ax.axvline(0.0, color="#475569", ls="--", lw=0.95, zorder=1)
    for i in range(ng):
        c = colors[i % len(colors)]
        ax.errorbar(eff[i], ys[i], xerr=1.96 * se[i], fmt="o", color=c, ecolor=c,
                    markersize=5.2, elinewidth=1.4, capsize=2.6, markeredgecolor="white", markeredgewidth=0.5, zorder=3)
        ax.text(0.88, ys[i], f"k={ks[i]}", ha="right", va="center", fontsize=6.8, color="#475569")
    pooled = float(np.sum(eff / (se ** 2)) / np.sum(1.0 / (se ** 2)))
    p_se = float(1.0 / np.sqrt(np.sum(1.0 / (se ** 2))))
    dx = [pooled - 1.96 * p_se, pooled, pooled + 1.96 * p_se, pooled]
    dy = [0.0, 0.28, 0.0, -0.28]
    ax.fill(dx, dy, color=colors[0], edgecolor="#1F2937", lw=0.7, zorder=4)
    ax.set_yticks(np.concatenate([[0], ys]))
    ax.set_yticklabels(["Overall"] + groups, fontsize=7.4)
    ax.set_xlim(-0.55, 0.92)
    ax.set_ylim(-0.65, ng + 0.65)
    ax.set_xlabel(spec["xl"], fontsize=7.8)
    style_ax(ax)
    
    axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
    n_pts = 75
    f_se = rng.uniform(0.04, 0.26, n_pts)
    f_eff = pooled + rng.normal(0, f_se * 0.95)
    f_prec = 1.0 / f_se
    p_lim = np.linspace(0.03, 0.28, 60)
    axb.plot(pooled - 1.96 * p_lim, 1.0 / p_lim, ls="--", color="#64748B", lw=0.9)
    axb.plot(pooled + 1.96 * p_lim, 1.0 / p_lim, ls="--", color="#64748B", lw=0.9)
    axb.axvline(pooled, color=colors[0], lw=1.1, ls="-")
    axb.scatter(f_eff, f_prec, s=16, color=colors[1], alpha=0.75, edgecolors="white", lw=0.35, zorder=3)
    axb.text(0.05, 0.93, "Egger p = 0.24", transform=axb.transAxes, fontsize=7.0, color="#334155")
    axb.set_xlim(pooled - 0.68, pooled + 0.68)
    axb.set_ylim(2, 26)
    axb.set_xlabel(spec["xl"], fontsize=7.8)
    axb.set_ylabel("Precision (1 / SE)", fontsize=7.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Subgroup forest plot (95% CI)", colors[0])
    draw_badge(fig, 0.618, "b", "Publication-bias funnel plot", colors[0])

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
