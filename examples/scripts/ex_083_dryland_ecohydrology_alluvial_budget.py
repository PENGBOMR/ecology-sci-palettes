"""Example 083: 干旱流域降水在蒸散入渗与径流中的桑基分配 (A08 - 桑基通量分配与周转时间)."""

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

CODE = "083"
SEED = 15403
STUDY_ZH = '干旱流域降水在蒸散入渗与径流中的桑基分配'
STUDY_EN = 'Ecohydrological water-balance Sankey partitioning in a semi-arid watershed'
SCRIPT_NAME = "ex_083_dryland_ecohydrology_alluvial_budget.py"
OUT_REL = "examples/figures/theme_09_dryland_ecohydrology/ex_083_dryland_ecohydrology_alluvial_budget.png"
SPEC = {'src': ['Rain\n78%', 'Snowmelt\n22%', 'Run-on\n0%'],
 'mid': ['Canopy', 'Biocrust', 'Bare soil'],
 'dst': ['Transp.', 'Evap.', 'Recharge', 'Runoff'],
 'bar_yl': 'Share of MAP (%)'}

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

    ax = fig.add_axes([0.045, 0.135, 0.535, 0.640])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 106)
    ax.axis("off")
    
    def ribbon(x0, y0a, y0b, x1, y1a, y1b, col, alpha=0.45):
        t = np.linspace(0, 1, 60)
        s = 3 * t ** 2 - 2 * t ** 3
        xs = x0 + (x1 - x0) * t
        ya = y0a + (y1a - y0a) * s
        yb = y0b + (y1b - y0b) * s
        ax.fill_between(xs, ya, yb, color=col, alpha=alpha, edgecolor="none", zorder=2)
    
    # Sources -> Pools -> Fates (exact mass conservation = 100)
    src_vals = [50, 32, 18]
    mid_vals = [36, 38, 26]
    dst_vals = [30, 28, 24, 18]
    
    def stack_pos(vals, gap=4.0):
        tot = sum(vals) + gap * (len(vals) - 1)
        y = 52.0 - tot / 2.0
        out = []
        for v in vals:
            out.append((y, y + v))
            y += v + gap
        return out
    
    s_pos = stack_pos(src_vals, 4.0)
    m_pos = stack_pos(mid_vals, 4.0)
    d_pos = stack_pos(dst_vals, 3.0)
    
    f_sm = [[22, 18, 10], [10, 12, 10], [4, 8, 6]]
    s_cur = [a for a, _ in s_pos]
    m_cur = [a for a, _ in m_pos]
    for i in range(3):
        for j in range(3):
            v = f_sm[i][j]
            ribbon(1.35, s_cur[i], s_cur[i] + v, 4.75, m_cur[j], m_cur[j] + v, colors[i % len(colors)], 0.48)
            s_cur[i] += v
            m_cur[j] += v
    
    f_md = [[14, 10, 8, 4], [10, 12, 8, 8], [6, 6, 8, 6]]
    m_cur = [a for a, _ in m_pos]
    d_cur = [a for a, _ in d_pos]
    for i in range(3):
        for j in range(4):
            v = f_md[i][j]
            ribbon(5.25, m_cur[i], m_cur[i] + v, 8.65, d_cur[j], d_cur[j] + v, colors[(i + 1) % len(colors)], 0.46)
            m_cur[i] += v
            d_cur[j] += v
    
    for i, (ya, yb) in enumerate(s_pos):
        c = colors[i % len(colors)]
        ax.add_patch(plt.Rectangle((0.95, ya), 0.40, yb - ya, facecolor=c, edgecolor="white", lw=0.7, zorder=4))
        ax.text(0.85, (ya + yb) / 2, spec["src"][i], ha="right", va="center", fontsize=6.9, color="#1F2937")
    for i, (ya, yb) in enumerate(m_pos):
        c = colors[(i + 1) % len(colors)]
        ax.add_patch(plt.Rectangle((4.75, ya), 0.50, yb - ya, facecolor=c, edgecolor="white", lw=0.7, zorder=4))
        ax.text(5.0, (ya + yb) / 2, spec["mid"][i], ha="center", va="center", fontsize=6.8, color="white", fontweight="bold", zorder=5)
    for i, (ya, yb) in enumerate(d_pos):
        c = colors[i % len(colors)]
        ax.add_patch(plt.Rectangle((8.65, ya), 0.40, yb - ya, facecolor=c, edgecolor="white", lw=0.7, zorder=4))
        ax.text(9.15, (ya + yb) / 2, spec["dst"][i], ha="left", va="center", fontsize=6.9, color="#1F2937")
    
    axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
    vals = rng.uniform(12, 42, 4)
    errs = vals * 0.11
    x = np.arange(4)
    axb.bar(x, vals, width=0.58, color=[colors[i % len(colors)] for i in range(4)],
            edgecolor="white", yerr=errs, error_kw=dict(ecolor="#334155", lw=0.9, capsize=2.5))
    axb.set_xticks(x)
    axb.set_xticklabels(spec["dst"], fontsize=7.0, rotation=14)
    axb.set_ylim(0, float((vals + errs).max()) * 1.25)
    axb.set_ylabel(spec["bar_yl"], fontsize=7.8)
    style_ax(axb)
    draw_badge(fig, 0.036, "a", "Mass-conserving Sankey flux budget", colors[0])
    draw_badge(fig, 0.618, "b", "Fate turnover / share summary", colors[0])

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
