"""Example 070: 二十年来山地十种优势植物海拔迁移哑铃图 (A20 - 配对哑铃变幅与速率分布)."""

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

CODE = "070"
SEED = 14870
STUDY_ZH = '二十年来山地十种优势植物海拔迁移哑铃图'
STUDY_EN = 'Paired dumbbell elevational shifts of ten montane plant species over two decades'
SCRIPT_NAME = "ex_070_biodiversity_traits_dumbbell_shift.py"
OUT_REL = "examples/figures/theme_07_biodiversity_traits/ex_070_biodiversity_traits_dumbbell_shift.png"
SPEC = {'items': ['Abies',
           'Picea',
           'Betula',
           'Rhodod.',
           'Acer',
           'Quercus',
           'Fagus',
           'Carex',
           'Festuca',
           'Kobresia'],
 'xl': 'Elevation (m a.s.l.)',
 'pair': ['2004', '2024']}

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

    ax = fig.add_axes([0.115, 0.165, 0.455, 0.595])
    items = spec["items"]
    ni = len(items)
    v0 = np.linspace(28, 72, ni) + rng.normal(0, 3.0, ni)
    delta = rng.uniform(5.0, 22.0, ni) * rng.choice([1, 1, 1, -1], ni)
    v1 = v0 + delta
    ord_ = np.argsort(delta)
    items_s = [items[i] for i in ord_]
    v0, v1, delta = v0[ord_], v1[ord_], delta[ord_]
    ys = np.arange(ni)
    for i in range(ni):
        lc = colors[-1] if delta[i] < 0 else colors[0]
        ax.plot([v0[i], v1[i]], [ys[i], ys[i]], color=to_rgba(lc, 0.65), lw=2.3, zorder=2)
    ax.scatter(v0, ys, s=36, facecolor="white", edgecolor=colors[1], lw=1.4, label=spec["pair"][0], zorder=3)
    ax.scatter(v1, ys, s=40, color=colors[0], edgecolor="white", lw=0.5, label=spec["pair"][1], zorder=4)
    ax.set_yticks(ys)
    ax.set_yticklabels(items_s, fontsize=7.2)
    ax.set_xlabel(spec["xl"], fontsize=7.6)
    ax.legend(loc="lower right", frameon=False, fontsize=6.8)
    style_ax(ax)
    
    axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
    axb.axvline(0.0, color="#475569", ls="--", lw=0.9)
    xs = np.linspace(float(delta.min()) - 8, float(delta.max()) + 8, 120)
    kde = stats.gaussian_kde(delta)(xs)
    axb.fill_between(xs, 0, kde, color=to_rgba(colors[1], 0.35))
    axb.plot(xs, kde, color=colors[0], lw=1.6)
    axb.scatter(delta, np.full_like(delta, 0.002), s=22, color=colors[-1], zorder=4, alpha=0.85)
    axb.set_xlabel("Paired shift (Δ)", fontsize=7.6)
    axb.set_ylabel("Density", fontsize=7.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Paired dumbbell shift comparison", colors[0])
    draw_badge(fig, 0.618, "b", "Distribution of shift magnitudes", colors[0])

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
