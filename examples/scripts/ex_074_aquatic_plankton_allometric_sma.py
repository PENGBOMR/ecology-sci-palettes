"""Example 074: 浮游植物粒径与细胞代谢率异速生长标度图 (A24 - 异速生长标度与 SMA 斜率)."""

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

CODE = "074"
SEED = 15034
STUDY_ZH = '浮游植物粒径与细胞代谢率异速生长标度图'
STUDY_EN = 'Allometric scaling of metabolic rate versus cell volume across five plankton clades'
SCRIPT_NAME = "ex_074_aquatic_plankton_allometric_sma.py"
OUT_REL = "examples/figures/theme_08_aquatic_plankton/ex_074_aquatic_plankton_allometric_sma.png"
SPEC = {'groups': ['Diatom', 'Dinoflag.', 'Cyanobac.', 'Haptoph.', 'Picoeuk.'],
 'xl': 'log$_{10}$(Biovolume)',
 'yl': 'log$_{10}$(Metabolism)'}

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
    groups = spec["groups"]
    slopes_true = [0.68, 0.74, 0.81, 0.88, 0.62]
    slopes_est, slope_se = [], []
    xs_ref = np.linspace(0.2, 3.0, 50)
    ax.plot(xs_ref, 0.5 + 0.75 * xs_ref, color="#334155", ls="--", lw=1.0, label="Slope 0.75")
    for i, gname in enumerate(groups):
        x = rng.uniform(0.35 + 0.18 * i, 2.0 + 0.22 * i, 34)
        y = 0.25 + 0.14 * i + slopes_true[i] * x + rng.normal(0, 0.14, len(x))
        c = colors[i % len(colors)]
        ax.scatter(x, y, s=14, color=c, alpha=0.76, edgecolors="white", lw=0.25, label=gname)
        sl, ic, rv, _, se = stats.linregress(x, y)
        # SMA slope = sign(r) * sy/sx
        sma = np.sign(sl) * np.std(y, ddof=1) / np.std(x, ddof=1)
        ic_sma = y.mean() - sma * x.mean()
        xg = np.linspace(x.min(), x.max(), 20)
        ax.plot(xg, ic_sma + sma * xg, color=c, lw=1.55)
        slopes_est.append(sma)
        slope_se.append(se * 1.1)
    ax.set_xlabel(spec["xl"], fontsize=7.6)
    ax.set_ylabel(spec["yl"], fontsize=7.6)
    ax.legend(loc="upper left", frameon=False, fontsize=6.0, ncol=2, columnspacing=0.6)
    style_ax(ax)
    
    axb = fig.add_axes([0.655, 0.165, 0.295, 0.595])
    axb.axvline(0.75, color="#334155", ls="--", lw=0.95, label="Theory (0.75)")
    ys = np.arange(len(groups))
    for i in range(len(groups)):
        c = colors[i % len(colors)]
        axb.errorbar(slopes_est[i], ys[i], xerr=1.96 * slope_se[i], fmt="o", markersize=6.0,
                     color=c, ecolor=c, elinewidth=1.5, capsize=2.6, markeredgecolor="white", markeredgewidth=0.5)
    axb.set_yticks(ys)
    axb.set_yticklabels(groups, fontsize=7.4)
    axb.set_xlabel("SMA scaling slope α (95% CI)", fontsize=7.6)
    axb.legend(loc="lower right", frameon=False, fontsize=6.4)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Log-log allometric scaling (SMA)", colors[0])
    draw_badge(fig, 0.618, "b", "Scaling exponent α vs 0.75", colors[0])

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
