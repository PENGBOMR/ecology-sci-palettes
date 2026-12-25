"""Example 068: 授粉网络退化导致植物群落崩溃的分岔与预警 (A18 - 折叠分岔稳态与临界预警信号)."""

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

CODE = "068"
SEED = 14788
STUDY_ZH = '授粉网络退化导致植物群落崩溃的分岔与预警'
STUDY_EN = 'Pollination network tipping point and early-warning signals under species loss'
SCRIPT_NAME = "ex_068_biodiversity_traits_bifurcation_ews.py"
OUT_REL = "examples/figures/theme_07_biodiversity_traits/ex_068_biodiversity_traits_bifurcation_ews.png"
SPEC = {'xl': 'Habitat loss fraction', 'yl': 'Network persistence', 'ews_t': 'Perturbation step'}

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

    ax = fig.add_axes([0.075, 0.165, 0.455, 0.595])
    y_eq = np.linspace(-1.85, 1.85, 300)
    x_eq = 5.0 - 0.9 * (y_eq ** 3 - 3.0 * y_eq)
    m_hi = y_eq >= 1.0
    m_mid = (y_eq > -1.0) & (y_eq < 1.0)
    m_lo = y_eq <= -1.0
    ax.plot(x_eq[m_hi], y_eq[m_hi] + 2.5, color=colors[0], lw=2.1, label="Resilient state")
    ax.plot(x_eq[m_mid], y_eq[m_mid] + 2.5, color="#64748B", lw=1.4, ls="--", label="Unstable ridge")
    ax.plot(x_eq[m_lo], y_eq[m_lo] + 2.5, color=colors[-1], lw=2.1, label="Degraded state")
    xs_s = rng.uniform(3.3, 6.6, 26)
    ys_s = np.where(xs_s < 6.4, 3.85 + rng.normal(0, 0.14, 26), 1.05 + rng.normal(0, 0.14, 26))
    ax.scatter(xs_s, ys_s, s=16, color=colors[1], alpha=0.80, edgecolors="white", lw=0.35, zorder=4)
    ax.annotate("", xy=(6.8, 1.15), xytext=(6.8, 3.4),
                arrowprops=dict(arrowstyle="-|>", color=colors[-1], lw=1.4, ls="--"))
    ax.text(6.95, 2.3, "Tipping\n" + r"F$_1$", fontsize=6.9, color=colors[-1], va="center")
    ax.set_xlabel(spec["xl"], fontsize=7.6)
    ax.set_ylabel(spec["yl"], fontsize=7.6)
    ax.legend(loc="lower left", frameon=False, fontsize=6.6)
    style_ax(ax)
    
    axb = fig.add_axes([0.615, 0.165, 0.335, 0.595])
    t = np.linspace(0, 100, 120)
    ar1 = 0.25 + 0.58 * (1 / (1 + np.exp(-(t - 68) / 14))) + rng.normal(0, 0.025, len(t))
    var = 0.18 + 0.72 * np.exp((t - 98) / 28) + rng.normal(0, 0.03, len(t))
    axb.axvline(84, color="#475569", ls="--", lw=1.0, label="Transition t*")
    axb.plot(t, ar1, color=colors[0], lw=1.55, label="AR(1) (τ = 0.82)")
    axb.plot(t, var, color=colors[-1], lw=1.55, label="Variance (τ = 0.76)")
    axb.set_xlim(0, 100)
    axb.set_xlabel(spec["ews_t"], fontsize=7.6)
    axb.set_ylabel("Scaled EWS indicator", fontsize=7.6)
    axb.legend(loc="upper left", frameon=False, fontsize=6.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Fold bifurcation & state transition", colors[0])
    draw_badge(fig, 0.618, "b", "Early-warning slowing-down signals", colors[0])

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
