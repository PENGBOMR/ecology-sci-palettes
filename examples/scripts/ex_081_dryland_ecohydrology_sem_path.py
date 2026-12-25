"""Example 081: 降水脉动生物结皮与入渗驱动荒漠生产力的路径 (A06 - 结构方程路径与总效应分解)."""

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

CODE = "081"
SEED = 15321
STUDY_ZH = '降水脉动生物结皮与入渗驱动荒漠生产力的路径'
STUDY_EN = 'SEM path diagram of rainfall, biocrust cover, infiltration, and dryland productivity'
SCRIPT_NAME = "ex_081_dryland_ecohydrology_sem_path.py"
OUT_REL = "examples/figures/theme_09_dryland_ecohydrology/ex_081_dryland_ecohydrology_sem_path.png"
SPEC = {'nodes': ['Rain\nPulse',
           'Biocrust\nCover',
           'Water\nInfiltr.',
           'Soil\nMoisture',
           'Dryland\nANPP'],
 'r2': ['-', '0.44', '0.61', '0.69', '0.78'],
 'eff_yl': 'Standardized effect'}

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

    ax = fig.add_axes([0.045, 0.145, 0.540, 0.625])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    nodes = spec["nodes"]
    r2s = spec["r2"]
    pos = [(1.3, 3.5), (4.4, 5.5), (4.4, 1.5), (6.3, 3.5), (8.95, 3.5)]
    bw, bh = 1.68, 1.28
    
    edges = [
        (0, 1, 0.58, True), (0, 2, -0.44, True), (0, 3, 0.36, True),
        (1, 3, 0.42, True), (2, 3, 0.49, True), (1, 4, 0.31, True),
        (3, 4, 0.64, True), (2, 4, 0.14, False),
    ]
    for u, v, beta, sig in edges:
        x1, y1 = pos[u]; x2, y2 = pos[v]
        dx, dy = x2 - x1, y2 - y1
        dist = np.hypot(dx, dy)
        sx, sy = x1 + dx * 0.90 / dist, y1 + dy * 0.72 / dist
        ex, ey = x2 - dx * 0.90 / dist, y2 - dy * 0.72 / dist
        ec = colors[0] if (sig and beta > 0) else (colors[-1] if (sig and beta < 0) else "#94A3B8")
        lw = 1.0 + 2.6 * abs(beta)
        ls = "-" if sig else "--"
        ax.annotate("", xy=(ex, ey), xytext=(sx, sy),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28",
                                    color=ec, lw=lw, ls=ls, shrinkA=0, shrinkB=0), zorder=2)
        mx, my = (sx + ex) / 2.0, (sy + ey) / 2.0
        if (u, v) == (1, 4):
            mx, my = mx + 0.15, my + 0.25
        elif (u, v) == (2, 4):
            mx, my = mx + 0.15, my - 0.25
        ax.text(mx, my, f"{beta:+.2f}" + ("*" if sig else ""), ha="center", va="center",
                fontsize=6.8, fontweight="bold" if sig else "normal", color="#1E293B",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#E2E8F0", lw=0.6), zorder=4)
    
    for i, (cx, cy) in enumerate(pos):
        c = colors[i % len(colors)]
        ax.add_patch(FancyBboxPatch((cx - bw / 2, cy - bh / 2), bw, bh,
                                    boxstyle="round,pad=0.04,rounding_size=0.18",
                                    facecolor=to_rgba(c, 0.20), edgecolor=c, lw=1.45, zorder=3))
        label_txt = nodes[i] + (f"\nR² = {r2s[i]}" if r2s[i] != "-" else "")
        ax.text(cx, cy, label_txt, ha="center", va="center", fontsize=7.6, fontweight="bold",
                color="#111827", zorder=5)
    
    ax.text(5.0, 0.28, "Fit: Fisher C = 4.12, p = 0.39, CFI = 0.99, RMSEA = 0.028  (* p < 0.05)",
            ha="center", va="center", fontsize=7.1, color="#475569")
    
    axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
    preds = [n.replace("\n", " ") for n in nodes[:4]]
    direct = np.array([0.08, 0.31, 0.14, 0.64])
    indirect = np.array([0.52, 0.27, 0.31, 0.0])
    total = direct + indirect
    x = np.arange(4)
    w = 0.25
    axb.bar(x - w, direct, w, color=colors[0], label="Direct", edgecolor="white")
    axb.bar(x, indirect, w, color=colors[1], label="Indirect", edgecolor="white")
    axb.bar(x + w, total, w, color=colors[-1], label="Total", edgecolor="white")
    axb.set_xticks(x)
    axb.set_xticklabels(preds, fontsize=6.6, rotation=16)
    axb.set_ylim(0, 0.88)
    axb.set_ylabel(spec["eff_yl"], fontsize=7.8)
    axb.legend(loc="upper left", frameon=False, fontsize=6.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Structural equation path diagram", colors[0])
    draw_badge(fig, 0.618, "b", "Direct, indirect & total effects", colors[0])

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
