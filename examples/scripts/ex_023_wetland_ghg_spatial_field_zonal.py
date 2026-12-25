"""Example 023: 中国东部湿地蓝碳埋藏速率异常空间场与纬向带 (A23 - 区域格网异常场与纬向带状)."""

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

CODE = "023"
SEED = 12943
STUDY_ZH = '中国东部湿地蓝碳埋藏速率异常空间场与纬向带'
STUDY_EN = 'Spatial anomaly field and latitudinal gradient of coastal wetland blue carbon burial'
SCRIPT_NAME = "ex_023_wetland_ghg_spatial_field_zonal.py"
OUT_REL = "examples/figures/theme_03_wetland_ghg/ex_023_wetland_ghg_spatial_field_zonal.png"
SPEC = {'cb_label': 'Burial rate (g C m$^{-2}$ yr$^{-1}$)', 'z_xl': 'Zonal burial rate'}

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
    lon = np.linspace(80, 130, 120)
    lat = np.linspace(20, 52, 95)
    LN, LT = np.meshgrid(lon, lat)
    Z = (2.4 * np.exp(-0.5 * ((LN - 114) / 9) ** 2 - 0.5 * ((LT - 32) / 8) ** 2)
         - 1.9 * np.exp(-0.5 * ((LN - 92) / 8) ** 2 - 0.5 * ((LT - 39) / 7) ** 2)
         + 0.65 * np.sin((LN - 80) / 10) * np.cos((LT - 20) / 9))
    # Smooth realistic irregular regional polygon mask
    cx, cy = 105.0, 36.0
    ang = np.arctan2((LT - cy) / 14.5, (LN - cx) / 22.0)
    rad_norm = np.hypot((LN - cx) / 22.0, (LT - cy) / 14.5)
    bound = 0.88 + 0.12 * np.sin(3 * ang + 0.5) + 0.08 * np.cos(5 * ang)
    Zm = np.ma.masked_where(rad_norm > bound, Z)
    cf = ax.contourf(LN, LT, Zm, levels=22, cmap=cmap)
    ax.contour(LN, LT, np.where(rad_norm <= bound, 1.0, 0.0), levels=[0.5], colors="#334155", linewidths=0.95)
    # Field stations inside domain
    slon, slat = [], []
    while len(slon) < 18:
        lx, ly = rng.uniform(84, 126), rng.uniform(22, 49)
        a = np.arctan2((ly - cy) / 14.5, (lx - cx) / 22.0)
        r = np.hypot((lx - cx) / 22.0, (ly - cy) / 14.5)
        b = 0.88 + 0.12 * np.sin(3 * a + 0.5) + 0.08 * np.cos(5 * a)
        if r < b * 0.86:
            slon.append(lx); slat.append(ly)
    ax.scatter(slon, slat, s=18, color="white", edgecolors="#111827", lw=0.75, zorder=5, label="Field sites")
    ax.set_xlabel("Longitude (°E)", fontsize=7.6)
    ax.set_ylabel("Latitude (°N)", fontsize=7.6)
    ax.set_xlim(78, 132); ax.set_ylim(18, 54)
    ax.legend(loc="lower left", frameon=False, fontsize=6.4)
    style_ax(ax)
    
    cax = fig.add_axes([0.558, 0.165, 0.011, 0.595])
    cb = fig.colorbar(cf, cax=cax)
    cb.ax.tick_params(labelsize=6.5)
    cb.set_label(spec["cb_label"], fontsize=6.7, labelpad=2.5)
    cb.outline.set_linewidth(0.55)
    
    axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
    zmean = np.ma.mean(Zm, axis=1).filled(np.nan)
    zsd = np.ma.std(Zm, axis=1).filled(np.nan)
    ok = ~np.isnan(zmean)
    axb.axvline(0, color="#64748B", ls="--", lw=0.8)
    axb.fill_betweenx(lat[ok], zmean[ok] - zsd[ok], zmean[ok] + zsd[ok], color=to_rgba(colors[1], 0.24))
    axb.plot(zmean[ok], lat[ok], color=colors[0], lw=1.7)
    axb.set_ylim(18, 54)
    axb.set_xlabel(spec["z_xl"], fontsize=7.6)
    axb.set_ylabel("Latitude (°N)", fontsize=7.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Gridded spatial anomaly field & sites", colors[0])
    draw_badge(fig, 0.618, "b", "Zonal mean ± SD profile", colors[0])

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
