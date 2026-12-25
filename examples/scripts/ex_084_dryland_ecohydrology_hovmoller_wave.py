"""Example 084: 干旱区土壤水分亏缺指数时空 Hovmöller 演变 (A09 - Hovmöller 时空演变与纬向均值)."""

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

CODE = "084"
SEED = 15444
STUDY_ZH = '干旱区土壤水分亏缺指数时空 Hovmöller 演变'
STUDY_EN = 'Seasonal-latitudinal Hovmoller map of dryland root-zone soil moisture deficit'
SCRIPT_NAME = "ex_084_dryland_ecohydrology_hovmoller_wave.py"
OUT_REL = "examples/figures/theme_09_dryland_ecohydrology/ex_084_dryland_ecohydrology_hovmoller_wave.png"
SPEC = {'cb_label': 'SWD anomaly', 'z_xl': 'Zonal deficit'}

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
    mo = np.linspace(1, 12, 120)
    lat = np.linspace(-10, 70, 90)
    M, L = np.meshgrid(mo, lat)
    Z = (np.sin(2 * np.pi * (M - 3.5) / 12.0) * np.exp(-0.5 * ((L - 42.0) / 22.0) ** 2) * 3.2
         + 0.8 * np.cos(2 * np.pi * M / 12.0) * (L < 15) + 0.35 * np.sin(L / 12.0))
    cf = ax.contourf(M, L, Z, levels=22, cmap=cmap)
    ax.contour(M, L, Z, levels=6, colors="#334155", linewidths=0.45, alpha=0.55)
    ax.set_xticks([1, 3, 5, 7, 9, 11])
    ax.set_xticklabels(["Jan", "Mar", "May", "Jul", "Sep", "Nov"], fontsize=7.2)
    ax.set_yticks([-10, 10, 30, 50, 70])
    ax.set_yticklabels(["10°S", "10°N", "30°N", "50°N", "70°N"], fontsize=7.2)
    ax.set_xlabel("Month", fontsize=7.8)
    ax.set_ylabel("Latitude", fontsize=7.8)
    
    cax = fig.add_axes([0.570, 0.165, 0.012, 0.595])
    cb = fig.colorbar(cf, cax=cax)
    cb.ax.tick_params(labelsize=6.6)
    cb.set_label(spec["cb_label"], fontsize=7.2, labelpad=3.0)
    cb.outline.set_linewidth(0.55)
    
    axb = fig.add_axes([0.675, 0.165, 0.275, 0.595])
    zmean = Z.mean(axis=1)
    zsd = Z.std(axis=1)
    axb.axvline(0, color="#64748B", ls="--", lw=0.8)
    axb.fill_betweenx(lat, zmean - zsd, zmean + zsd, color=to_rgba(colors[1], 0.24))
    axb.plot(zmean, lat, color=colors[0], lw=1.7)
    axb.set_yticks([-10, 10, 30, 50, 70])
    axb.set_yticklabels(["10°S", "10°N", "30°N", "50°N", "70°N"], fontsize=7.2)
    axb.set_xlabel(spec["z_xl"], fontsize=7.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Month-by-latitude Hovmöller field", colors[0])
    draw_badge(fig, 0.618, "b", "Latitudinal zonal mean ± SD", colors[0])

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
