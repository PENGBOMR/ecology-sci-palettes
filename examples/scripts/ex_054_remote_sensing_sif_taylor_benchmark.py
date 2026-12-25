"""Example 054: 多颗卫星反演总初级生产力的泰勒精度评估 (A04 - 泰勒图与季节偏差评估)."""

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

CODE = "054"
SEED = 14214
STUDY_ZH = '多颗卫星反演总初级生产力的泰勒精度评估'
STUDY_EN = 'Taylor diagram benchmarking five satellite GPP products against flux towers'
SCRIPT_NAME = "ex_054_remote_sensing_sif_taylor_benchmark.py"
OUT_REL = "examples/figures/theme_06_remote_sensing_sif/ex_054_remote_sensing_sif_taylor_benchmark.png"
SPEC = {'models': ['TROP-SIF', 'OCO2-SIF', 'MOD17', 'GLASS', 'VPM'],
 'bias_yl': 'GPP bias (g C m$^{-2}$ d$^{-1}$)'}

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

    ax = fig.add_axes([0.055, 0.155, 0.405, 0.615])
    ax.set_aspect("equal")
    max_sd = 1.45
    # Quarter arcs for SD
    th_arc = np.linspace(0, np.pi / 2, 160)
    ax.plot(max_sd * np.cos(th_arc), max_sd * np.sin(th_arc), color="#334155", lw=1.1)
    for sd in [0.5, 1.0]:
        ax.plot(sd * np.cos(th_arc), sd * np.sin(th_arc),
                color="#334155" if sd == 1.0 else "#CBD5E1",
                ls="--" if sd == 1.0 else ":", lw=1.0 if sd == 1.0 else 0.7)
    # Correlation spokes
    for rv in [0.4, 0.6, 0.8, 0.9, 0.95, 0.99]:
        ang = np.arccos(rv)
        ax.plot([0, max_sd * np.cos(ang)], [0, max_sd * np.sin(ang)], color="#E2E8F0", lw=0.7)
        ax.text((max_sd + 0.04) * np.cos(ang), (max_sd + 0.04) * np.sin(ang), f"{rv}",
                fontsize=6.2, color="#475569", ha="left", va="bottom")
    # Centered RMSE arcs around (1,0)
    for cr in [0.25, 0.5, 0.75, 1.0]:
        ang = np.linspace(0, np.pi, 120)
        cx = 1.0 + cr * np.cos(ang)
        cy = cr * np.sin(ang)
        m = (cx >= 0) & (cy >= 0) & (np.hypot(cx, cy) <= max_sd)
        ax.plot(cx[m], cy[m], color="#CBD5E1", ls=":", lw=0.75)
    
    models = spec["models"]
    sds = [0.96, 1.12, 0.84, 1.24, 0.76]
    rs = [0.94, 0.88, 0.83, 0.76, 0.90]
    ax.scatter([1.0], [0.0], s=120, marker="*", color="#111827", zorder=6, label="Obs. ref.")
    for i, mname in enumerate(models):
        ang = np.arccos(rs[i])
        mx, my = sds[i] * np.cos(ang), sds[i] * np.sin(ang)
        c = colors[i % len(colors)]
        ax.scatter([mx], [my], s=66, color=c, edgecolors="#1F2937", lw=0.6, zorder=5, label=mname)
    ax.set_xlim(0, 1.56)
    ax.set_ylim(0, 1.56)
    ax.set_xticks([0, 0.5, 1.0, 1.4])
    ax.set_yticks([0, 0.5, 1.0, 1.4])
    ax.set_xlabel("Normalized SD", fontsize=7.8)
    ax.set_ylabel("Normalized SD", fontsize=7.8)
    ax.text(0.86, 0.86, "Correlation R", transform=ax.transAxes, fontsize=7.0, rotation=-45,
            ha="center", va="center", color="#475569")
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 0.72), frameon=False, fontsize=6.3, labelspacing=0.45)
    style_ax(ax)
    
    axb = fig.add_axes([0.595, 0.165, 0.355, 0.595])
    mo = np.arange(1, 13)
    axb.axhline(0, color="#475569", ls="--", lw=0.85)
    for i, mname in enumerate(models):
        amp = 0.6 + 0.35 * (i + 1)
        y = amp * np.sin(2 * np.pi * (mo - 2.0 - 0.6 * i) / 12.0) + rng.normal(0, 0.14, 12)
        c = colors[i % len(colors)]
        axb.plot(mo, y, color=c, lw=1.45, marker="o", markersize=3.2, label=mname)
        axb.fill_between(mo, y - 0.26, y + 0.26, color=c, alpha=0.10)
    axb.set_xticks(mo)
    axb.set_xlim(0.8, 12.2)
    axb.set_ylim(-3.1, 3.6)
    axb.set_xlabel("Month", fontsize=7.8)
    axb.set_ylabel(spec["bias_yl"], fontsize=7.6)
    axb.legend(loc="upper right", frameon=False, fontsize=6.0, ncol=3, columnspacing=0.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Taylor diagram benchmark", colors[0])
    draw_badge(fig, 0.618, "b", "Seasonal bias trajectories (± SD)", colors[0])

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
