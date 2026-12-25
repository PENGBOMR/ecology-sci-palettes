"""Example 089: 气候放牧与生物结皮对草地碳库贡献的方差分解 (A14 - 方差分解韦恩图与层次分割)."""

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

CODE = "089"
SEED = 15649
STUDY_ZH = '气候放牧与生物结皮对草地碳库贡献的方差分解'
STUDY_EN = 'Variation partitioning of dryland SOC stocks among climate, grazing, and biocrust'
SCRIPT_NAME = "ex_089_dryland_ecohydrology_vpa_venn_hp.py"
OUT_REL = "examples/figures/theme_09_dryland_ecohydrology/ex_089_dryland_ecohydrology_vpa_venn_hp.png"
SPEC = {'sets': ['Climate', 'Grazing\npress.', 'Biocrust\n& root'],
 'preds': ['MAP', 'AI', 'SR', 'G-dur', 'Crust', 'Root', 'Clay']}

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

    ax = fig.add_axes([0.045, 0.130, 0.485, 0.640])
    ax.set_aspect("equal")
    ax.axis("off")
    centers = [(-0.85, 0.55), (0.85, 0.55), (0.0, -0.82)]
    r = 1.48
    for i, (cx, cy) in enumerate(centers):
        c = colors[i % len(colors)]
        ax.add_patch(plt.Circle((cx, cy), r, facecolor=to_rgba(c, 0.34), edgecolor=c, lw=1.6))
        tx = cx * 1.95 if i < 2 else 0.0
        ty = cy + 1.55 if i < 2 else -2.55
        ax.text(tx, ty, spec["sets"][i], ha="center", va="center", fontsize=8.0, fontweight="bold", color="#111827")
    
    parts = [
        (-1.30, 0.80, "14.2%"), (1.30, 0.80, "11.6%"), (0.0, -1.55, "9.8%"),
        (0.0, 0.92, "12.4%"), (-0.75, -0.45, "8.6%"), (0.75, -0.45, "7.3%"),
        (0.0, 0.08, "15.1%"),
    ]
    for px, py, txt in parts:
        ax.text(px, py, txt, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#111827")
    ax.text(2.45, -2.35, "Residuals: 21.0%", ha="right", va="center", fontsize=7.4, color="#475569")
    ax.set_xlim(-2.95, 2.95)
    ax.set_ylim(-2.95, 2.75)
    
    axb = fig.add_axes([0.625, 0.165, 0.325, 0.595])
    preds = spec["preds"]
    imp = np.sort(rng.uniform(4.5, 22.0, len(preds)))
    imp = imp / imp.sum() * 79.0
    ys = np.arange(len(preds))
    bar_c = [colors[i % len(colors)] for i in range(len(preds))]
    axb.barh(ys, imp, color=bar_c, height=0.62, edgecolor="white")
    for i, v in enumerate(imp):
        axb.text(v + 0.4, ys[i], f"{v:.1f}%", va="center", fontsize=6.8, color="#334155")
    axb.set_yticks(ys)
    axb.set_yticklabels(preds, fontsize=7.4)
    axb.set_xlim(0, float(imp.max()) * 1.24)
    axb.set_xlabel("Individual explained variance (%)", fontsize=7.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Variation partitioning Venn (adj. R²)", colors[0])
    draw_badge(fig, 0.618, "b", "Hierarchical predictor importance", colors[0])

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
