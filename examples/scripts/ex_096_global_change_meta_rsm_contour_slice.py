"""Example 096: 高浓度 CO2 与增温双因子影响 NPP 的响应曲面 (A21 - 双因子响应曲面与边际切片)."""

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

CODE = "096"
SEED = 15936
STUDY_ZH = '高浓度 CO2 与增温双因子影响 NPP 的响应曲面'
STUDY_EN = 'Response surface of ecosystem NPP across elevated CO2 and warming gradients'
SCRIPT_NAME = "ex_096_global_change_meta_rsm_contour_slice.py"
OUT_REL = "examples/figures/theme_10_global_change_meta/ex_096_global_change_meta_rsm_contour_slice.png"
SPEC = {'xl': 'eCO$_2$ (+ppm)',
 'yl': 'Warming (+°C)',
 'cb_label': 'NPP change (%)',
 'slice_lab': ['+0°C', '+2°C', '+4°C']}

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

    ax = fig.add_axes([0.075, 0.165, 0.445, 0.595])
    x = np.linspace(-3, 3, 90)
    y = np.linspace(-3, 3, 90)
    X, Y = np.meshgrid(x, y)
    Z = 25.0 - 1.6 * (X - 0.6) ** 2 - 1.3 * (Y - 0.4) ** 2 + 0.9 * X * Y
    cf = ax.contourf(X, Y, Z, levels=20, cmap=cmap)
    cs = ax.contour(X, Y, Z, levels=7, colors="#334155", linewidths=0.55, alpha=0.7)
    ax.clabel(cs, inline=True, fontsize=5.8, fmt="%.0f")
    idx_max = np.unravel_index(np.argmax(Z), Z.shape)
    ax.scatter([X[idx_max]], [Y[idx_max]], s=90, marker="*", color="#111827", edgecolor="white", lw=0.5, zorder=5)
    ax.set_xlabel(spec["xl"], fontsize=7.6)
    ax.set_ylabel(spec["yl"], fontsize=7.6)
    
    cax = fig.add_axes([0.530, 0.165, 0.011, 0.595])
    cb = fig.colorbar(cf, cax=cax)
    cb.ax.tick_params(labelsize=6.6)
    cb.set_label(spec["cb_label"], fontsize=6.9, labelpad=2.5)
    cb.outline.set_linewidth(0.55)
    
    axb = fig.add_axes([0.635, 0.165, 0.315, 0.595])
    y_vals = [-1.8, 0.0, 1.8]
    for i, yv in enumerate(y_vals):
        ys = 25.0 - 1.6 * (x - 0.6) ** 2 - 1.3 * (yv - 0.4) ** 2 + 0.9 * x * yv
        c = colors[i * 2 % len(colors)] if len(colors) >= 5 else colors[i % len(colors)]
        axb.fill_between(x, ys - 1.5, ys + 1.5, color=to_rgba(c, 0.16))
        axb.plot(x, ys, color=c, lw=1.7, label=f"Slice {spec['slice_lab'][i]}")
    axb.set_xlabel(spec["xl"], fontsize=7.6)
    axb.set_ylabel(spec["cb_label"], fontsize=7.4)
    axb.legend(loc="lower center", frameon=False, fontsize=6.5)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "2D response surface & optimum", colors[0])
    draw_badge(fig, 0.618, "b", "Marginal slices (± 95% CI)", colors[0])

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
