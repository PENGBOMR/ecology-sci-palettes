"""Example 010: 冠层内生菌与叶际微生物共现网络角色划分 (A10 - 生态共现网络与 Zi-Pi 角色)."""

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

CODE = "010"
SEED = 12410
STUDY_ZH = '冠层内生菌与叶际微生物共现网络角色划分'
STUDY_EN = 'Phyllosphere microbial co-occurrence network and Zi-Pi topological roles across stands'
SCRIPT_NAME = "ex_010_forest_flux_eco_network_zp.py"
OUT_REL = "examples/figures/theme_01_forest_flux/ex_010_forest_flux_eco_network_zp.png"
SPEC = {'clusters': ['Cluster I', 'Cluster II', 'Cluster III', 'Cluster IV'],
 'role_title': 'Taxa Zi-Pi roles'}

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

    ax = fig.add_axes([0.055, 0.130, 0.455, 0.640])
    ax.set_aspect("equal")
    ax.axis("off")
    n_nodes = 36
    clusters = spec["clusters"]
    node_grp = np.repeat(np.arange(4), 9)
    angles = np.zeros(n_nodes)
    centers_a = [np.pi * 0.25, np.pi * 0.75, np.pi * 1.25, np.pi * 1.75]
    xs = np.zeros(n_nodes); ys = np.zeros(n_nodes)
    for g in range(4):
        cx, cy = 0.72 * np.cos(centers_a[g]), 0.72 * np.sin(centers_a[g])
        for k in range(9):
            idx = g * 9 + k
            ang = 2 * np.pi * k / 9.0 + rng.uniform(-0.18, 0.18)
            rr = rng.uniform(0.24, 0.44)
            xs[idx], ys[idx] = cx + rr * np.cos(ang), cy + rr * np.sin(ang)
    
    deg = np.zeros(n_nodes)
    for i in range(n_nodes):
        for j in range(i + 1, n_nodes):
            same = node_grp[i] == node_grp[j]
            p_edge = 0.44 if same else 0.045
            if rng.random() < p_edge:
                deg[i] += 1; deg[j] += 1
                pos_link = rng.random() < (0.85 if same else 0.45)
                ec = to_rgba(colors[node_grp[i] % len(colors)], 0.36 if same else 0.22)
                if not pos_link:
                    ec = to_rgba("#94A3B8", 0.32)
                ax.plot([xs[i], xs[j]], [ys[i], ys[j]], color=ec,
                        lw=0.95 if same else 0.65, ls="-" if pos_link else "--", zorder=1)
    for g in range(4):
        m = node_grp == g
        c = colors[g % len(colors)]
        ax.scatter(xs[m], ys[m], s=28 + 13 * deg[m], color=c, edgecolors="white",
                   lw=0.65, zorder=3, label=clusters[g])
    ax.set_xlim(-1.42, 1.42)
    ax.set_ylim(-1.38, 1.38)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=4, frameon=False, fontsize=6.8)
    
    axb = fig.add_axes([0.595, 0.165, 0.355, 0.595])
    pi = np.clip(rng.beta(1.5, 2.2, n_nodes) * 0.92, 0.0, 0.88)
    zi = rng.normal(0.1, 1.15, n_nodes)
    zi[2] = 2.85; zi[19] = 2.68; pi[2] = 0.32; pi[19] = 0.72
    axb.axvline(0.62, color="#64748B", ls="--", lw=0.9)
    axb.axhline(2.5, color="#64748B", ls="--", lw=0.9)
    for g in range(4):
        m = node_grp == g
        axb.scatter(pi[m], zi[m], s=32, color=colors[g % len(colors)], alpha=0.84,
                    edgecolors="white", lw=0.45, zorder=3)
    axb.text(0.04, 3.02, "Cluster hubs", fontsize=6.4, color="#475569")
    axb.text(0.64, 3.02, "Network hubs", fontsize=6.4, color="#475569")
    axb.text(0.64, -2.1, "Connectors", fontsize=6.4, color="#475569")
    axb.text(0.04, -2.1, "Peripherals", fontsize=6.4, color="#475569")
    axb.set_xlim(-0.04, 0.95)
    axb.set_ylim(-2.4, 3.35)
    axb.set_xlabel("Participation coefficient (Pi)", fontsize=7.6)
    axb.set_ylabel("Within-cluster connectivity (Zi)", fontsize=7.6)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Co-occurrence network (4 clusters)", colors[0])
    draw_badge(fig, 0.618, "b", spec["role_title"], colors[0])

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
