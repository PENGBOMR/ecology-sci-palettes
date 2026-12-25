"""Example 011: 土壤呼吸与土温在四个湿润梯度下的滞回环 (A11 - 昼夜与季节滞回环)."""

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

CODE = "011"
SEED = 12451
STUDY_ZH = '土壤呼吸与土温在四个湿润梯度下的滞回环'
STUDY_EN = 'Temperature hysteresis loops of soil respiration across four soil moisture regimes'
SCRIPT_NAME = "ex_011_soil_microbiome_hysteresis_loop.py"
OUT_REL = "examples/figures/theme_02_soil_microbiome/ex_011_soil_microbiome_hysteresis_loop.png"
SPEC = {'groups': ['Dry', 'Sub-dry', 'Moist', 'Wet'],
 'xl': 'Soil temperature (°C)',
 'yl': 'Rs (μmol m$^{-2}$ s$^{-1}$)',
 'area_yl': 'Hysteresis index'}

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

    ax = fig.add_axes([0.075, 0.165, 0.475, 0.595])
    t = np.linspace(0, 2 * np.pi, 180)
    groups = spec["groups"]
    phases = [0.75, 0.52, 0.30, 0.16]
    amps_y = [2.4, 1.9, 1.4, 0.95]
    areas = []
    for i, gname in enumerate(groups):
        x = 5.0 + 3.8 * np.sin(t)
        y = 3.2 + amps_y[i] * np.sin(t + phases[i])
        c = colors[i % len(colors)]
        ax.plot(x, y, color=c, lw=1.7, label=gname)
        ax.fill(x, y, color=to_rgba(c, 0.08))
        # Direction arrow at t = 0.8 and t = 3.9
        for idx in (22, 112):
            ax.annotate("", xy=(x[idx + 2], y[idx + 2]), xytext=(x[idx], y[idx]),
                        arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.35",
                                        color=c, lw=1.3))
        areas.append(abs(np.pi * 3.8 * amps_y[i] * np.sin(phases[i])))
    ax.set_xlabel(spec["xl"], fontsize=7.8)
    ax.set_ylabel(spec["yl"], fontsize=7.8)
    ax.legend(loc="upper left", frameon=False, fontsize=6.8)
    style_ax(ax)
    
    axb = fig.add_axes([0.645, 0.165, 0.305, 0.595])
    x = np.arange(len(groups))
    errs = np.array(areas) * 0.11
    axb.bar(x, areas, width=0.58, color=[colors[i % len(colors)] for i in range(len(groups))],
            edgecolor="white", yerr=errs, error_kw=dict(ecolor="#334155", lw=0.9, capsize=2.5))
    axb.set_xticks(x)
    axb.set_xticklabels(groups, fontsize=7.2, rotation=12)
    axb.set_ylim(0, max(areas) * 1.32)
    axb.set_ylabel(spec["area_yl"], fontsize=7.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Parametric hysteresis loops", colors[0])
    draw_badge(fig, 0.618, "b", "Loop area / lag magnitude", colors[0])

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
