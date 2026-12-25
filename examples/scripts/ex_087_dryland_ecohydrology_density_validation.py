"""Example 087: 生态水文模型估算干旱草原蒸散量的密度验证 (A12 - 核密度 1:1 验证与 Bland-Altman)."""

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

CODE = "087"
SEED = 15567
STUDY_ZH = '生态水文模型估算干旱草原蒸散量的密度验证'
STUDY_EN = 'Density 1:1 validation of ecohydrological evapotranspiration estimates in drylands'
SCRIPT_NAME = "ex_087_dryland_ecohydrology_density_validation.py"
OUT_REL = "examples/figures/theme_09_dryland_ecohydrology/ex_087_dryland_ecohydrology_density_validation.png"
SPEC = {'xl': 'Observed ET (mm d$^{-1}$)',
 'yl': 'Simulated ET (mm d$^{-1}$)',
 'diff_yl': 'Sim - Obs (mm d$^{-1}$)'}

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

    ax = fig.add_axes([0.075, 0.165, 0.425, 0.595])
    n = 480
    obs = np.clip(rng.normal(50, 16, n), 6, 94)
    pred = obs * 0.94 + 3.0 + rng.normal(0, 6.8, n)
    xy = np.vstack([obs, pred])
    dens = stats.gaussian_kde(xy)(xy)
    order = dens.argsort()
    obs, pred, dens = obs[order], pred[order], dens[order]
    sc = ax.scatter(obs, pred, c=dens, s=13, cmap=cmap, edgecolors="none", alpha=0.88, zorder=3)
    lo, hi = 0, 100
    ax.plot([lo, hi], [lo, hi], color="#475569", ls="--", lw=1.0, label="1:1 line")
    sl, ic, rv, _, _ = stats.linregress(obs, pred)
    rmse = float(np.sqrt(np.mean((pred - obs) ** 2)))
    xs = np.linspace(lo, hi, 50)
    ax.plot(xs, ic + sl * xs, color=colors[0], lw=1.6, label="OLS fit")
    ax.text(0.05, 0.94, f"R² = {rv**2:.2f}\nRMSE = {rmse:.2f}", transform=ax.transAxes,
            va="top", fontsize=7.2, color="#1F2937")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.set_xlabel(spec["xl"], fontsize=7.6)
    ax.set_ylabel(spec["yl"], fontsize=7.6)
    ax.legend(loc="lower right", frameon=False, fontsize=6.6)
    style_ax(ax)
    
    cax = fig.add_axes([0.508, 0.165, 0.011, 0.595])
    cb = fig.colorbar(sc, cax=cax)
    cb.set_ticks([])
    cb.set_label("Point density", fontsize=6.9, labelpad=2.5)
    cb.outline.set_linewidth(0.55)
    
    axb = fig.add_axes([0.620, 0.165, 0.330, 0.595])
    mean_v = 0.5 * (obs + pred)
    diff_v = pred - obs
    mb, sd = float(diff_v.mean()), float(diff_v.std())
    axb.scatter(mean_v, diff_v, s=10, color=colors[1], alpha=0.58, edgecolors="none")
    axb.axhline(mb, color=colors[0], lw=1.4, label=f"Bias ({mb:+.2f})")
    axb.axhline(mb + 1.96 * sd, color=colors[-1], ls="--", lw=1.0, label="±1.96 SD")
    axb.axhline(mb - 1.96 * sd, color=colors[-1], ls="--", lw=1.0)
    axb.set_xlabel("Mean of Obs & Pred", fontsize=7.6)
    axb.set_ylabel(spec["diff_yl"], fontsize=7.6)
    axb.legend(loc="upper right", frameon=False, fontsize=6.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Kernel-density 1:1 validation", colors[0])
    draw_badge(fig, 0.618, "b", "Bland-Altman residual agreement", colors[0])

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
