"""Example 075: 湖泊浮游动物昼夜垂直迁移节律与重叠度图 (A25 - 24 小时昼夜节律与生态位重叠)."""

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

CODE = "075"
SEED = 15075
STUDY_ZH = '湖泊浮游动物昼夜垂直迁移节律与重叠度图'
STUDY_EN = 'Circular 24-hour diel vertical migration rhythm and overlap of zooplankton guilds'
SCRIPT_NAME = "ex_075_aquatic_plankton_circular_diel_overlap.py"
OUT_REL = "examples/figures/theme_08_aquatic_plankton/ex_075_aquatic_plankton_circular_diel_overlap.png"
SPEC = {'guilds': ['Daphnia', 'Copepod', 'Rotifer', 'Chaoborus'],
 'ov_pair': ('Daphnia', 'Copepod'),
 'yl': 'Activity density'}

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

    ax = fig.add_axes([0.055, 0.135, 0.425, 0.635], projection="polar")
    guilds = spec["guilds"]
    th = np.linspace(0, 2 * np.pi, 180)
    centers_h = [11.5, 13.8, 22.0, 15.2]
    kappas = [2.4, 1.9, 1.6, 2.8]
    curves = []
    for i, gname in enumerate(guilds):
        mu = 2 * np.pi * centers_h[i] / 24.0
        dens = np.exp(kappas[i] * np.cos(th - mu))
        dens = dens / dens.max()
        curves.append(dens)
        c = colors[i % len(colors)]
        ax.plot(th, dens, color=c, lw=1.6, label=gname)
        ax.fill(th, dens, color=to_rgba(c, 0.14))
        ax.annotate("", xy=(mu, 0.92), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.18,head_length=0.30",
                                    color=c, lw=1.2))
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.radians([0, 90, 180, 270]))
    ax.set_xticklabels(["0 h", "6 h", "12 h", "18 h"], fontsize=7.2)
    ax.set_yticks([0.5, 1.0])
    ax.set_yticklabels(["0.5", "1.0"], fontsize=5.8, color="#475569")
    ax.grid(color="#CBD5E1", ls="--", lw=0.5)
    ax.spines["polar"].set_color("#475569")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=4, frameon=False, fontsize=6.4)
    
    axb = fig.add_axes([0.565, 0.165, 0.385, 0.595])
    hr = np.linspace(0, 24, 240)
    th2 = 2 * np.pi * hr / 24.0
    g1, g2 = spec["ov_pair"]
    d1 = np.exp(kappas[0] * np.cos(th2 - 2 * np.pi * centers_h[0] / 24.0))
    d2 = np.exp(kappas[1] * np.cos(th2 - 2 * np.pi * centers_h[1] / 24.0))
    d1 = d1 / np.trapezoid(d1, hr)
    d2 = d2 / np.trapezoid(d2, hr)
    ov = np.minimum(d1, d2)
    delta_ov = float(np.trapezoid(ov, hr))
    axb.plot(hr, d1, color=colors[0], lw=1.7, label=g1)
    axb.plot(hr, d2, color=colors[1], lw=1.7, label=g2)
    axb.fill_between(hr, 0, ov, color=to_rgba(colors[-1], 0.32), label=f"Overlap Δ = {delta_ov:.2f}")
    axb.set_xlim(0, 24)
    axb.set_xticks([0, 4, 8, 12, 16, 20, 24])
    axb.set_xlabel("Hour of day (h)", fontsize=7.6)
    axb.set_ylabel(spec["yl"], fontsize=7.6)
    axb.legend(loc="upper right", frameon=False, fontsize=6.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "24-hour circular activity rose", colors[0])
    draw_badge(fig, 0.618, "b", "Temporal niche overlap (Δ)", colors[0])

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
