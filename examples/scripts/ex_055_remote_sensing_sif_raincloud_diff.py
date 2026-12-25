"""Example 055: 五大生物群系春季 SIF 异常值的云雨分布 (A05 - 云雨分布与均值差置信区间)."""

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

CODE = "055"
SEED = 14255
STUDY_ZH = '五大生物群系春季 SIF 异常值的云雨分布'
STUDY_EN = 'Raincloud comparison of spring solar-induced fluorescence anomalies across biomes'
SCRIPT_NAME = "ex_055_remote_sensing_sif_raincloud_diff.py"
OUT_REL = "examples/figures/theme_06_remote_sensing_sif/ex_055_remote_sensing_sif_raincloud_diff.png"
SPEC = {'groups': ['Boreal', 'Temperate', 'Subtrop.', 'Tropical', 'Dryland'],
 'xl': 'SIF anomaly (z-score)',
 'diff_xl': 'Diff. vs Boreal'}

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

    ax = fig.add_axes([0.105, 0.165, 0.475, 0.595])
    groups = spec["groups"]
    ng = len(groups)
    all_d = []
    means = [2.2, 1.85, 1.45, 1.15, 0.90][:ng]
    for i in range(ng):
        d = rng.normal(means[i], 0.34 + 0.04 * (i % 3), 75)
        all_d.append(d)
        c = colors[i % len(colors)]
        xs = np.linspace(d.min() - 0.4, d.max() + 0.4, 120)
        kde = stats.gaussian_kde(d)(xs)
        kde = kde / kde.max() * 0.44
        y0 = i
        ax.fill_between(xs, y0 + 0.04, y0 + 0.04 + kde, color=to_rgba(c, 0.58), zorder=3)
        ax.plot(xs, y0 + 0.04 + kde, color=c, lw=1.0, zorder=4)
        q1, med, q3 = np.percentile(d, [25, 50, 75])
        ax.add_patch(plt.Rectangle((q1, y0 - 0.08), q3 - q1, 0.10, facecolor="white",
                                   edgecolor="#1F2937", lw=0.9, zorder=5))
        ax.plot([med, med], [y0 - 0.08, y0 + 0.02], color="#111827", lw=1.4, zorder=6)
        ax.scatter(d, rng.uniform(y0 - 0.32, y0 - 0.13, len(d)), s=7.5, color=c, alpha=0.58,
                   edgecolors="none", zorder=2)
    ax.set_yticks(np.arange(ng))
    ax.set_yticklabels(groups, fontsize=7.6)
    ax.set_ylim(-0.55, ng - 0.25)
    ax.set_xlabel(spec["xl"], fontsize=7.8)
    style_ax(ax)
    
    axb = fig.add_axes([0.675, 0.165, 0.275, 0.595])
    axb.axvline(0.0, color="#475569", ls="--", lw=0.9)
    ref = all_d[0]
    for i in range(1, ng):
        diff = float(all_d[i].mean() - ref.mean())
        se = float(np.sqrt(all_d[i].var(ddof=1) / len(all_d[i]) + ref.var(ddof=1) / len(ref)))
        c = colors[i % len(colors)]
        axb.errorbar(diff, i, xerr=1.96 * se, fmt="o", markersize=6.2, color=c,
                     ecolor=c, elinewidth=1.6, capsize=3.0, markeredgecolor="white", markeredgewidth=0.6)
    axb.set_yticks(np.arange(1, ng))
    axb.set_yticklabels([f"{groups[i]}" for i in range(1, ng)], fontsize=7.4)
    axb.set_ylim(0.35, ng - 0.35)
    axb.set_xlabel(spec["diff_xl"], fontsize=7.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Raincloud distributions (KDE + IQR + raw)", colors[0])
    draw_badge(fig, 0.618, "b", "Mean difference vs reference (95% CI)", colors[0])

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
