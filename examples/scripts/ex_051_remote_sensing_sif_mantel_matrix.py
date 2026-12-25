"""Example 051: 叶绿素荧光与植被指数对环境变量 Mantel 关联 (A01 - Mantel 矩阵关联网络)."""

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

CODE = "051"
SEED = 14091
STUDY_ZH = '叶绿素荧光与植被指数对环境变量 Mantel 关联'
STUDY_EN = 'Mantel network between satellite SIF/vegetation indices and climate anomalies'
SCRIPT_NAME = "ex_051_remote_sensing_sif_mantel_matrix.py"
OUT_REL = "examples/figures/theme_06_remote_sensing_sif/ex_051_remote_sensing_sif_mantel_matrix.png"
SPEC = {'guilds': ['SIF', 'NIRv', 'EVI'],
 'vars': ['PAR', 'VPD', 'LST', 'SM', 'Prcp', 'LAI', 'CO2'],
 'bar_xl': 'Partial Mantel r'}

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

    ax = fig.add_axes([0.055, 0.135, 0.505, 0.635])
    ax.set_aspect("equal")
    ax.axis("off")
    vars_ = spec["vars"]
    guilds = spec["guilds"]
    n = len(vars_)
    base_mat = rng.normal(0.0, 0.36, (n, n))
    corr = np.clip(0.5 * (base_mat + base_mat.T), -0.92, 0.92)
    np.fill_diagonal(corr, 1.0)
    for i in range(n):
        for j in range(i, n):
            x, y = j, (n - 1) - i
            ax.add_patch(plt.Rectangle((x - 0.48, y - 0.48), 0.96, 0.96,
                                       facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6))
            val = corr[i, j]
            sz = 0.16 + 0.72 * abs(val)
            c = cmap((val + 1.0) / 2.0)
            ax.add_patch(plt.Rectangle((x - sz / 2, y - sz / 2), sz, sz,
                                       facecolor=c, edgecolor="white", lw=0.45))
        ax.text(i - 0.60, (n - 1) - i, vars_[i], ha="right", va="center", fontsize=8.0, fontweight="bold", color="#1F2937")
        ax.text(i, n - 0.35, vars_[i], ha="left", va="bottom", fontsize=7.6, rotation=32, color="#334155")
    
    g_ys = [5.1, 3.0, 0.9]
    mantel_r = rng.uniform(0.08, 0.62, (len(guilds), n))
    for gi, gname in enumerate(guilds):
        gx, gy = -3.3, g_ys[gi]
        ax.text(gx - 0.18, gy, gname, ha="right", va="center", fontsize=8.6, fontweight="bold", color=colors[gi % len(colors)])
        ax.scatter([gx], [gy], s=48, color=colors[gi % len(colors)], zorder=5, edgecolors="white", lw=0.8)
        for i in range(n):
            tx, ty = i - 1.38, (n - 1) - i
            rv = mantel_r[gi, i]
            lc = colors[0] if rv >= 0.42 else (colors[1] if rv >= 0.25 else "#CBD5E1")
            lw = 2.6 if rv >= 0.42 else (1.45 if rv >= 0.25 else 0.75)
            al = 0.88 if rv >= 0.25 else 0.55
            ctrl = ((gx + tx) * 0.48, gy * 0.62 + ty * 0.38 - 0.35)
            path = Path([(gx, gy), ctrl, (tx, ty)], [Path.MOVETO, Path.CURVE3, Path.CURVE3])
            ax.add_patch(PathPatch(path, facecolor="none", edgecolor=lc, lw=lw, alpha=al, zorder=2))
    ax.set_xlim(-4.35, n - 0.25)
    ax.set_ylim(-0.65, n + 0.55)
    
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=-1, vmax=1))
    cax = fig.add_axes([0.562, 0.22, 0.011, 0.46])
    cb = fig.colorbar(sm, cax=cax)
    cb.set_ticks([-1, -0.5, 0, 0.5, 1])
    cb.ax.tick_params(labelsize=6.6, length=2.0)
    cb.set_label("Pearson r", fontsize=7.2, labelpad=3.0)
    cb.outline.set_linewidth(0.6)
    
    axb = fig.add_axes([0.655, 0.165, 0.295, 0.595])
    mean_r = mantel_r.mean(axis=0)
    se_r = mantel_r.std(axis=0) / np.sqrt(len(guilds))
    idx = np.argsort(mean_r)
    y_pos = np.arange(n)
    bar_cols = [colors[0] if v >= 0.38 else (colors[1] if v >= 0.28 else colors[2]) for v in mean_r[idx]]
    axb.barh(y_pos, mean_r[idx], xerr=se_r[idx] * 0.6, color=bar_cols, edgecolor="white",
             height=0.64, error_kw=dict(ecolor="#374151", lw=0.8, capsize=2.0))
    axb.set_yticks(y_pos)
    axb.set_yticklabels([vars_[i] for i in idx], fontsize=7.6)
    axb.set_xlim(0, max(0.65, float(mean_r.max()) * 1.28))
    axb.set_xlabel(spec["bar_xl"], fontsize=7.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Pairwise correlation & Mantel links", colors[0])
    draw_badge(fig, 0.618, "b", "Mean partial Mantel strength", colors[0])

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
