"""Example 072: 春夏水华期硅藻甲藻蓝藻群落演替冲积堆叠 (A22 - 群落周转冲积堆叠与多样性)."""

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

CODE = "072"
SEED = 14952
STUDY_ZH = '春夏水华期硅藻甲藻蓝藻群落演替冲积堆叠'
STUDY_EN = 'Stacked phytoplankton community turnover across seven spring-summer bloom stages'
SCRIPT_NAME = "ex_072_aquatic_plankton_stacked_turnover.py"
OUT_REL = "examples/figures/theme_08_aquatic_plankton/ex_072_aquatic_plankton_stacked_turnover.png"
SPEC = {'stages': ['Pre', 'Init', 'Early', 'Peak', 'Shift', 'Late', 'Post'],
 'taxa': ['Diatom', 'Dino', 'Cyano', 'Chloro', 'Pico'],
 'div_yl': 'Plankton diversity'}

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

    ax = fig.add_axes([0.075, 0.165, 0.485, 0.595])
    stages = spec["stages"]
    taxa = spec["taxa"]
    ns = len(stages); nt = len(taxa)
    x = np.arange(ns)
    raw = np.zeros((ns, nt))
    for i in range(ns):
        base = np.array([
            42 - 5.2 * i,
            20 + 2.8 * np.sin(i * 0.7),
            14 + 3.2 * i * 0.7,
            12 + 1.8 * i,
            12 + 2.0 * (ns - 1 - i) * 0.5,
        ])
        raw[i] = np.clip(base, 4.0, None)
    props = raw / raw.sum(axis=1, keepdims=True) * 100.0
    bw = 0.56
    cum = np.zeros((ns, nt + 1))
    cum[:, 1:] = np.cumsum(props, axis=1)
    for k in range(nt):
        c = colors[k % len(colors)]
        ax.bar(x, props[:, k], bottom=cum[:, k], width=bw, color=c, edgecolor="white", lw=0.6, label=taxa[k], zorder=3)
        for i in range(ns - 1):
            xs_r = [x[i] + bw / 2, x[i + 1] - bw / 2]
            ax.fill_between(xs_r, [cum[i, k], cum[i + 1, k]], [cum[i, k + 1], cum[i + 1, k + 1]],
                            color=c, alpha=0.26, edgecolor="none", zorder=2)
    ax.set_xticks(x)
    ax.set_xticklabels(stages, fontsize=7.2)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Relative abundance (%)", fontsize=7.6)
    ax.legend(loc="upper center", ncol=5, frameon=False, fontsize=5.8, columnspacing=0.6, handlelength=1.0)
    style_ax(ax)
    
    axb = fig.add_axes([0.645, 0.165, 0.305, 0.595])
    shannon = 1.15 + 0.11 * x + 0.08 * np.sin(x)
    even = 0.55 + 0.04 * x - 0.02 * np.cos(x)
    axb.errorbar(x, shannon, yerr=0.08, fmt="o-", color=colors[0], lw=1.6, capsize=2.2, label="Shannon H'")
    axb.errorbar(x, even, yerr=0.05, fmt="s--", color=colors[-1], lw=1.5, capsize=2.2, label="Pielou J'")
    axb.set_xticks(x)
    axb.set_xticklabels(stages, fontsize=7.0)
    axb.set_ylabel(spec["div_yl"], fontsize=7.6)
    axb.set_ylim(0.25, 2.25)
    axb.legend(loc="upper left", frameon=False, fontsize=6.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Alluvial community turnover", colors[0])
    draw_badge(fig, 0.618, "b", "Alpha-diversity & evenness", colors[0])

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
