"""Example 069: 百年树轮宽度反映的森林生长波动小波周期谱 (A19 - 连续小波功率谱与全局周期)."""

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

CODE = "069"
SEED = 14829
STUDY_ZH = '百年树轮宽度反映的森林生长波动小波周期谱'
STUDY_EN = 'Wavelet power spectrum of century-long dendrochronology ring-width anomalies'
SCRIPT_NAME = "ex_069_biodiversity_traits_wavelet_spectrum.py"
OUT_REL = "examples/figures/theme_07_biodiversity_traits/ex_069_biodiversity_traits_wavelet_spectrum.png"
SPEC = {'t_xl': 'Calendar year', 'p_yl': 'Period (log$_2$ yr)', 'g_xl': 'Global power'}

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
    t = np.linspace(0, 100, 140)
    per = np.linspace(1, 6, 65)  # log2 period
    T, P = np.meshgrid(t, per)
    Z = (2.8 * np.exp(-0.5 * ((P - 3.6) / 0.55) ** 2) * (0.65 + 0.35 * np.sin(T / 16))
         + 2.1 * np.exp(-0.5 * ((P - 2.0) / 0.38) ** 2 - 0.5 * ((T - 60) / 22) ** 2)
         + 0.35 * np.cos(T / 6.0) * np.exp(-P / 4.0))
    Z = np.clip(Z, 0.0, None)
    cf = ax.contourf(T, P, Z, levels=22, cmap=cmap)
    ax.contour(T, P, Z, levels=[1.8], colors="#111827", linewidths=0.85)
    # Cone of influence edges
    coi = 1.0 + 0.12 * np.minimum(t, 100 - t)
    ax.fill_between(t, np.minimum(coi, 6.0), 6.0, color="white", alpha=0.45)
    ax.plot(t, np.minimum(coi, 6.0), color="#334155", ls="--", lw=0.8)
    ax.set_yticks([1, 2, 3, 4, 5, 6])
    ax.set_yticklabels(["2", "4", "8", "16", "32", "64"], fontsize=7.0)
    ax.set_xlabel(spec["t_xl"], fontsize=7.6)
    ax.set_ylabel(spec["p_yl"], fontsize=7.6)
    
    cax = fig.add_axes([0.570, 0.165, 0.012, 0.595])
    cb = fig.colorbar(cf, cax=cax)
    cb.ax.tick_params(labelsize=6.6)
    cb.set_label("Power", fontsize=7.0, labelpad=2.5)
    cb.outline.set_linewidth(0.55)
    
    axb = fig.add_axes([0.675, 0.165, 0.275, 0.595])
    gpow = Z.mean(axis=1)
    noise95 = 1.35 * np.exp(-0.08 * per)
    axb.plot(noise95, per, color="#64748B", ls="--", lw=1.0, label="95% red noise")
    axb.fill_betweenx(per, 0, gpow, color=to_rgba(colors[1], 0.25))
    axb.plot(gpow, per, color=colors[0], lw=1.7, label="Global power")
    axb.set_yticks([1, 2, 3, 4, 5, 6])
    axb.set_yticklabels(["2", "4", "8", "16", "32", "64"], fontsize=7.0)
    axb.set_xlabel(spec["g_xl"], fontsize=7.6)
    axb.legend(loc="upper right", frameon=False, fontsize=6.4)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Continuous wavelet power spectrum", colors[0])
    draw_badge(fig, 0.618, "b", "Global wavelet period profile", colors[0])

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
