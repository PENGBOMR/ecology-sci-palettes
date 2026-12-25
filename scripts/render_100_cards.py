import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy import stats
from scipy.cluster import hierarchy
from scipy.spatial.distance import pdist
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from matplotlib.patches import Ellipse, FancyBboxPatch
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL_JSON = os.path.join(ROOT, "palettes", "palettes_100.json")
CARDS_DIR = os.path.join(ROOT, "cards")
OV_DIR = os.path.join(ROOT, "overviews")

# ---------------------------------------------------------------------------
# Matplotlib global style
# ---------------------------------------------------------------------------
def init_mpl():
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Noto Sans SC", "Microsoft YaHei"]
    plt.rcParams["axes.edgecolor"] = "#374151"
    plt.rcParams["axes.linewidth"] = 0.85
    plt.rcParams["xtick.color"] = "#1F2937"
    plt.rcParams["ytick.color"] = "#1F2937"
    plt.rcParams["xtick.major.width"] = 0.72
    plt.rcParams["ytick.major.width"] = 0.72
    plt.rcParams["xtick.major.size"] = 2.8
    plt.rcParams["ytick.major.size"] = 2.8

ROW_BOTTOMS = [0.558, 0.302, 0.052]
PANEL_H = 0.172
COL_LEFTS = [0.068, 0.388, 0.706]
PANEL_W = 0.238

def style_cartesian(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.6, pad=1.8)
    ax.grid(False)

def draw_header(fig, p):
    hax = fig.add_axes([0.04, 0.800, 0.92, 0.185])
    hax.set_xlim(0, 1)
    hax.set_ylim(0, 1)
    hax.axis("off")

    primary = p["series"][0]
    hax.plot([0.015, 0.985], [0.975, 0.975], color=primary, lw=2.2, solid_capstyle="round")

    hax.text(0.5, 0.825, f"科研配色 · {p['zh_name']}", ha="center", va="center",
             fontsize=23.0, fontweight="bold", fontfamily="Noto Serif SC", color="#111827")
    hax.text(0.5, 0.655,
             f"NO.{p['code']} · {p['theme_zh']}  |  {p['chord_type']}低饱和方案",
             ha="center", va="center", fontsize=10.5, fontfamily="Noto Serif SC", color="#4B5563")

    swatches = p["swatches"]
    n = len(swatches)
    margin = 0.015
    gap = 0.014 if n <= 6 else 0.0085
    sw_w = (1.0 - 2 * margin - (n - 1) * gap) / n
    if n <= 6:
        hex_fs, rgb_fs, role_fs = 8.9, 6.8, 7.6
    else:
        hex_fs, rgb_fs, role_fs = 7.4, 5.7, 6.6

    sw_y, sw_h = 0.315, 0.235
    for i, sw in enumerate(swatches):
        x0 = margin + i * (sw_w + gap)
        rect = FancyBboxPatch(
            (x0, sw_y), sw_w, sw_h,
            boxstyle="round,pad=0.0,rounding_size=0.012",
            facecolor=sw["hex"], edgecolor="#CBD5E1", linewidth=0.85,
            transform=hax.transAxes, clip_on=False
        )
        hax.add_patch(rect)
        r, g, b = sw["rgb"]
        cx = x0 + sw_w / 2.0
        hax.text(cx, 0.228, sw["hex"], ha="center", va="center",
                 fontsize=hex_fs, fontweight="bold", fontfamily="Arial", color="#1F2937")
        hax.text(cx, 0.132, f"RGB({r},{g},{b})", ha="center", va="center",
                 fontsize=rgb_fs, fontfamily="Arial", color="#4B5563")
        hax.text(cx, 0.032, sw["role"], ha="center", va="center",
                 fontsize=role_fs, fontfamily="Noto Sans SC", color="#334155")

    fig.lines.append(matplotlib.lines.Line2D(
        [0.052, 0.948], [0.793, 0.793],
        transform=fig.transFigure, color="#E5E7EB", linewidth=0.9
    ))

def draw_badge(fig, row, col, letter, title_text, badge_color):
    x0 = COL_LEFTS[col]
    y_bot = ROW_BOTTOMS[row]
    by = y_bot + PANEL_H + 0.0155
    bw, bh = 0.022, 0.019
    bx = x0 - 0.016
    badge = FancyBboxPatch(
        (bx, by), bw, bh,
        boxstyle="round,pad=0.001,rounding_size=0.003",
        facecolor=badge_color, edgecolor="none",
        transform=fig.transFigure, zorder=10
    )
    fig.patches.append(badge)
    fig.text(bx + bw / 2.0, by + bh / 2.0 - 0.0005, letter,
             ha="center", va="center", fontsize=9.8, fontweight="bold",
             fontfamily="Arial", color="white", zorder=11)
    fig.text(bx + bw + 0.0085, by + bh / 2.0, title_text,
             ha="left", va="center", fontsize=11.0, fontweight="bold",
             fontfamily="Times New Roman", color="#1F2937", zorder=11)

def conf_ellipse(x, y, ax, color, n_std=2.0):
    cov = np.cov(x, y)
    vals, vecs = np.linalg.eigh(cov)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    theta = np.degrees(np.arctan2(*vecs[:, 0][::-1]))
    w, h = 2.0 * n_std * np.sqrt(np.maximum(vals, 1e-6))
    ax.add_patch(Ellipse(
        xy=(np.mean(x), np.mean(y)), width=w, height=h, angle=theta,
        facecolor=to_rgba(color, 0.19), edgecolor=color, linewidth=1.1, zorder=2
    ))

# ---------------------------------------------------------------------------
# Generic Reusable Ecological Panel Helpers
# ---------------------------------------------------------------------------
def draw_pca(ax, colors, rng, n_clusters, xlabel, ylabel):
    centers = [(-3.0, 2.0), (2.4, 2.0), (-2.2, -1.9), (1.8, -2.0), (0.0, 0.2)][:n_clusters]
    covs = [
        [[1.05, 0.42], [0.42, 0.85]],
        [[1.00, 0.25], [0.25, 0.80]],
        [[0.92, -0.28], [-0.28, 0.78]],
        [[1.08, 0.30], [0.30, 0.88]],
        [[0.75, 0.18], [0.18, 0.65]],
    ]
    for i in range(n_clusters):
        pts = rng.multivariate_normal(centers[i], covs[i], size=44)
        c = colors[i % len(colors)]
        conf_ellipse(pts[:, 0], pts[:, 1], ax, c)
        ax.scatter(pts[:, 0], pts[:, 1], s=11, color=c, alpha=0.88,
                   edgecolors="white", linewidths=0.22, zorder=3)
    ax.set_xlabel(xlabel, fontsize=7.2, fontfamily="Arial", labelpad=2.2)
    ax.set_ylabel(ylabel, fontsize=7.2, fontfamily="Arial", labelpad=1.8)
    ax.set_xlim(-6.0, 5.6)
    ax.set_ylim(-4.7, 4.7)
    style_cartesian(ax)

def draw_polar_rose(ax, colors, rng, mode="wind"):
    n_bins = 20
    theta = np.linspace(0, 2 * np.pi, n_bins, endpoint=False)
    if mode == "wind":
        radii = 6.0 + 11.0 * (0.6 * np.exp(-0.5 * ((theta - 0.8) / 0.55) ** 2)
                              + 0.45 * np.exp(-0.5 * ((theta - 3.9) / 0.65) ** 2)) + rng.uniform(1.0, 5.0, n_bins)
    else:
        radii = 5.5 + 10.5 * np.abs(np.sin(2.5 * theta + 0.35)) + rng.uniform(0.8, 4.2, n_bins)
    width = 2 * np.pi / n_bins * 0.90
    bar_cols = [colors[int(i * len(colors) / n_bins) % len(colors)] for i in range(n_bins)]
    ax.bar(theta, radii, width=width, color=bar_cols, alpha=0.86, edgecolor="white", linewidth=0.55)
    ax.set_theta_zero_location("E")
    ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(["0°", "45°", "90°", "135°", "180°", "225°", "270°", "315°"],
                       fontsize=5.9, fontfamily="Arial")
    ymax = max(18, int(np.ceil(radii.max() / 5.0) * 5))
    ticks = np.linspace(ymax / 4, ymax, 4).round(0).astype(int)
    ax.set_yticks(ticks)
    ax.set_yticklabels([str(t) for t in ticks], fontsize=5.4, fontfamily="Arial", color="#374151")
    ax.set_rlabel_position(67.5)
    for lbl in ax.get_yticklabels():
        lbl.set_bbox(dict(facecolor="white", alpha=0.72, edgecolor="none", pad=0.4))
    ax.grid(color="#CBD5E1", linewidth=0.48, linestyle="--", alpha=0.75)
    ax.spines["polar"].set_color("#4B5563")
    ax.spines["polar"].set_linewidth(0.72)
    ax.tick_params(axis="x", pad=0.4)

def draw_violin(ax, colors, rng, xlabels, ylabel, ylim=(-3.1, 3.1)):
    n = len(xlabels)
    shifts = [0.25, 0.55, -0.10, -0.35, 0.10][:n]
    data = [rng.normal(shifts[i], 0.85, 150) for i in range(n)]
    pos = np.arange(1, n + 1)
    parts = ax.violinplot(data, positions=pos, widths=0.68, showmeans=False,
                          showmedians=False, showextrema=False)
    for i, body in enumerate(parts["bodies"]):
        c = colors[i % len(colors)]
        body.set_facecolor(to_rgba(c, 0.58))
        body.set_edgecolor(c)
        body.set_linewidth(1.0)
    for i, d in enumerate(data):
        q1, med, q3 = np.percentile(d, [25, 50, 75])
        ax.plot([pos[i], pos[i]], [q1, q3], color="#1F2937", lw=2.3, zorder=3)
        ax.plot([pos[i], pos[i]], [np.percentile(d, 5), np.percentile(d, 95)],
                color="#374151", lw=0.8, zorder=2)
        ax.scatter([pos[i]], [med], s=13, color="white", edgecolors="#1F2937",
                   linewidths=0.75, zorder=4)
    ax.set_xticks(pos)
    ax.set_xticklabels(xlabels, fontsize=6.5, fontfamily="Arial")
    ax.set_ylim(*ylim)
    ax.set_ylabel(ylabel, fontsize=7.2, fontfamily="Arial", labelpad=1.8)
    style_cartesian(ax)

def draw_grouped_bars(ax, colors, xlabels, g_labels, ylabel, rng, signed=False):
    nx = len(xlabels)
    ng = len(g_labels)
    x = np.arange(nx)
    if signed:
        vals = rng.uniform(1.5, 4.8, (ng, nx))
        vals[:, 1] *= 1.25
        vals[:, 2] *= 0.85
    else:
        vals = rng.uniform(1.6, 4.6, (ng, nx))
        vals[1 % ng, 1 % nx] = 6.0
        vals[0, 1 % nx] = 4.3
    errs = 0.25 + 0.08 * vals
    bw = 0.78 / ng
    for i in range(ng):
        off = (i - (ng - 1) / 2.0) * bw
        c = colors[i % len(colors)]
        ax.bar(x + off, vals[i], width=bw * 0.92, color=to_rgba(c, 0.88),
               edgecolor=c, linewidth=0.52, yerr=errs[i],
               error_kw=dict(ecolor="#374151", lw=0.72, capsize=1.5, capthick=0.65),
               label=g_labels[i], zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels, fontsize=6.6, fontfamily="Arial")
    ax.set_ylim(0, float(np.max(vals + errs)) * 1.40)
    ax.set_ylabel(ylabel, fontsize=7.2, fontfamily="Arial", labelpad=1.8)
    ax.legend(loc="upper right", frameon=False, fontsize=5.6, ncol=2 if ng >= 4 else 1,
              columnspacing=0.65, handlelength=1.05, handletextpad=0.28,
              labelspacing=0.20, borderaxespad=0.22)
    style_cartesian(ax)

def draw_radial(ax, colors, rng, center_text):
    n_bars = 20
    ng = len(colors)
    theta = np.linspace(0, 2 * np.pi, n_bars, endpoint=False)
    heights = 24 + 46 * (0.45 + 0.55 * np.sin(theta - 0.8)) * 0.7 + rng.uniform(6, 22, n_bars)
    heights = np.clip(heights, 16, 62)
    width = 2 * np.pi / n_bars * 0.84
    bar_cols = [colors[int(i * ng / n_bars) % ng] for i in range(n_bars)]
    ax.bar(theta, heights, width=width, bottom=18, color=bar_cols,
           alpha=0.86, edgecolor="white", linewidth=0.48)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(theta[::2])
    ax.set_xticklabels([f"P{i+1}" for i in range(0, n_bars, 2)],
                       fontsize=5.6, fontfamily="Arial", color="#374151")
    ax.set_yticks([20, 45, 70])
    ax.set_yticklabels(["20", "45", "70"], fontsize=5.3, fontfamily="Arial", color="#4B5563")
    ax.set_rlim(0, 84)
    ax.set_rlabel_position(12)
    ax.grid(color="#CBD5E1", linewidth=0.45, linestyle="--", alpha=0.7)
    ax.spines["polar"].set_color("#9CA3AF")
    ax.spines["polar"].set_linewidth(0.65)
    ax.tick_params(axis="x", pad=0.2)
    ax.text(0.5, 0.5, center_text, transform=ax.transAxes, ha="center", va="center",
            fontsize=6.4, fontweight="bold", fontfamily="Arial", color="#374151")

def draw_polar_contour(fig, ax, cax, cmap, cb_label):
    th = np.linspace(0, 2 * np.pi, 180)
    r = np.linspace(0, 1.0, 80)
    TH, R = np.meshgrid(th, r)
    Z = 0.50 + 0.34 * np.cos(TH - 0.65) * R + 0.24 * np.sin(2 * TH + 0.4) * (R ** 1.25)
    Z = (Z - Z.min()) / (Z.max() - Z.min())
    levels = np.linspace(0.0, 1.0, 25)
    cf = ax.contourf(TH, R, Z, levels=levels, cmap=cmap, vmin=0.0, vmax=1.0)
    ax.contour(TH, R, Z, levels=[0.25, 0.50, 0.75], colors="#374151", linewidths=0.42, alpha=0.58)
    ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(["0°", "45°", "90°", "135°", "180°", "225°", "270°", "315°"],
                       fontsize=5.8, fontfamily="Arial")
    ax.set_yticks([0.25, 0.50, 0.75, 1.0])
    ax.set_yticklabels(["0.25", "0.50", "0.75", "1.0"], fontsize=5.1, fontfamily="Arial", color="#1F2937")
    ax.set_rlabel_position(45)
    ax.spines["polar"].set_color("#4B5563")
    ax.spines["polar"].set_linewidth(0.72)
    ax.tick_params(axis="x", pad=0.35)
    cb = fig.colorbar(cf, cax=cax, boundaries=levels)
    cb.set_ticks([0.0, 0.25, 0.5, 0.75, 1.0])
    cb.ax.tick_params(labelsize=5.8, width=0.5, length=1.8, pad=1.6)
    cb.outline.set_linewidth(0.55)
    cb.set_label(cb_label, fontsize=6.4, fontfamily="Arial", labelpad=2.8)

def draw_volcano(ax, c_down, c_up, rng, xlabel, ylabel):
    n = 600
    lfc = rng.normal(0, 1.85, n)
    logp = 0.42 * (lfc ** 2) + rng.exponential(1.25, n)
    lfc = np.clip(lfc, -5.8, 5.8)
    logp = np.clip(logp, 0.05, 9.6)
    down = (lfc <= -1.0) & (logp >= 1.3)
    up = (lfc >= 1.0) & (logp >= 1.3)
    ns = ~(down | up)
    ax.scatter(lfc[ns], logp[ns], s=7.2, color="#CBD5E1", alpha=0.76, edgecolors="none", zorder=2)
    ax.scatter(lfc[down], logp[down], s=9.0, color=c_down, alpha=0.82, edgecolors="none", zorder=3)
    ax.scatter(lfc[up], logp[up], s=9.0, color=c_up, alpha=0.82, edgecolors="none", zorder=3)
    ax.axvline(-1.0, color="#4B5563", lw=0.82, ls="--", zorder=4)
    ax.axvline(1.0, color="#4B5563", lw=0.82, ls="--", zorder=4)
    ax.axhline(1.3, color="#4B5563", lw=0.82, ls="--", zorder=4)
    ax.set_xlim(-6.2, 6.2)
    ax.set_ylim(0, 10.2)
    ax.set_xlabel(xlabel, fontsize=7.2, fontfamily="Arial", labelpad=2.2)
    ax.set_ylabel(ylabel, fontsize=7.2, fontfamily="Arial", labelpad=1.8)
    style_cartesian(ax)

def draw_dose_response(ax, colors, labels, xlabel, ylabel, fill_cool=None, fill_warm=None):
    x = np.logspace(-3, 1, 80)
    xm = np.logspace(-3, 1, 9)
    specs = [
        (0.12, 0.56, 0.20, 1.0),
        (0.14, 1.10, 0.16, 1.1),
        (0.16, 1.48, 0.10, 1.2),
        (0.18, 1.82, 0.07, 1.3),
    ]
    markers = ["o", "s", "^", "D"]
    for i, (lo, hi, ec50, h) in enumerate(specs):
        y = lo + (hi - lo) / (1 + (ec50 / x) ** h)
        ym = lo + (hi - lo) / (1 + (ec50 / xm) ** h)
        ci = 0.04 + 0.05 * y
        c = colors[i % len(colors)]
        bc = c
        if i == 0 and fill_cool is not None:
            bc = fill_cool
        elif i == 3 and fill_warm is not None:
            bc = fill_warm
        ax.fill_between(x, y - ci, y + ci, color=bc, alpha=0.22 if bc == c else 0.55, linewidth=0)
        ax.plot(x, y, color=c, lw=1.35, label=labels[i])
        ax.scatter(xm, ym, s=10.5, marker=markers[i], color=c, edgecolors="white", linewidths=0.28, zorder=4)
    ax.set_xscale("log")
    ax.set_xlim(8e-4, 1.25e1)
    ax.set_ylim(0, 2.18)
    ax.set_yticks([0.0, 0.4, 0.8, 1.2, 1.6, 2.0])
    ax.set_xlabel(xlabel, fontsize=7.2, fontfamily="Arial", labelpad=2.2)
    ax.set_ylabel(ylabel, fontsize=7.2, fontfamily="Arial", labelpad=1.8)
    ax.legend(loc="upper left", frameon=False, fontsize=5.8, handlelength=1.3,
              labelspacing=0.22, borderaxespad=0.30)
    style_cartesian(ax)

def draw_ridges(ax, colors, ylabels, xlabel):
    x = np.linspace(-4.2, 6.2, 240)
    ng = len(ylabels)
    means = [1.8, 1.0, 0.3, 1.25, 0.05, 0.65][:ng]
    sds = [1.22, 1.12, 1.02, 1.32, 1.10, 0.96][:ng]
    step = 0.72
    for i in range(ng):
        y0 = i * step
        dens = (0.78 * np.exp(-0.5 * ((x - means[i]) / sds[i]) ** 2)
                + 0.22 * np.exp(-0.5 * ((x - (means[i] - 1.3)) / 0.82) ** 2))
        dens = dens / dens.max() * 1.16
        c = colors[(ng - 1 - i) % len(colors)]
        ax.fill_between(x, y0, y0 + dens, color=to_rgba(c, 0.78), zorder=ng - i)
        ax.plot(x, y0 + dens, color="white", lw=1.35, zorder=ng - i + 0.1)
        ax.plot(x, y0 + dens, color=c, lw=0.92, zorder=ng - i + 0.2)
    ax.set_xlim(-4.2, 6.2)
    ax.set_ylim(-0.05, ng * step + 0.68)
    ax.set_yticks([i * step + 0.20 for i in range(ng)])
    ax.set_yticklabels(ylabels, fontsize=6.0, fontfamily="Arial")
    ax.set_xticks([-4, -2, 0, 2, 4, 6])
    ax.set_xlabel(xlabel, fontsize=7.2, fontfamily="Arial", labelpad=2.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=2.0)
    ax.tick_params(axis="x", labelsize=6.6, pad=1.8)

def draw_association(ax, colors, rng, xlabel, ylabel, band_color=None):
    n = 140
    x = rng.uniform(0.3, 9.7, n)
    y = 1.6 + 0.90 * x + rng.normal(0, 1.45, n)
    gidx = rng.integers(0, len(colors), n)
    for g in range(len(colors)):
        m = gidx == g
        ax.scatter(x[m], y[m], s=10.5, color=colors[g], alpha=0.80,
                   edgecolors="white", linewidths=0.22, zorder=3)
    slope, intercept, r_val, _, _ = stats.linregress(x, y)
    xs = np.linspace(0, 10, 100)
    ys = intercept + slope * xs
    t_crit = stats.t.ppf(0.975, df=n - 2)
    s_err = np.sqrt(np.sum((y - (intercept + slope * x)) ** 2) / (n - 2))
    ci = t_crit * s_err * np.sqrt(1.0 / n + ((xs - x.mean()) ** 2) / np.sum((x - x.mean()) ** 2))
    bc = band_color if band_color is not None else colors[1]
    ax.fill_between(xs, ys - ci, ys + ci, color=bc, alpha=0.35 if band_color else 0.22,
                    linewidth=0, zorder=2)
    ax.plot(xs, ys, color=colors[0], lw=1.55, zorder=4)
    ax.text(0.05, 0.92, f"r = {r_val:.2f}", transform=ax.transAxes,
            fontsize=6.6, fontfamily="Arial", color="#1F2937", va="top")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12.6)
    ax.set_xlabel(xlabel, fontsize=7.2, fontfamily="Arial", labelpad=2.2)
    ax.set_ylabel(ylabel, fontsize=7.2, fontfamily="Arial", labelpad=1.8)
    style_cartesian(ax)

def draw_heatmap(fig, ax_dend, ax_hm, cax, cmap, rng, xlabels, ylabels, rotate_x=False):
    mat = rng.normal(0, 0.95, size=(10, 8))
    mat[:4, :4] += 1.45
    mat[:4, 4:] -= 1.05
    mat[4:7, :3] -= 1.15
    mat[4:7, 3:6] += 1.25
    mat[7:, 4:] += 1.30
    mat[7:, :4] -= 0.95

    link = hierarchy.linkage(pdist(mat, metric="euclidean"), method="ward")
    dend = hierarchy.dendrogram(
        link, orientation="left", ax=ax_dend, no_labels=True,
        color_threshold=0, above_threshold_color="#4B5563"
    )
    ax_dend.invert_yaxis()
    ax_dend.axis("off")

    order = dend["leaves"]
    im = ax_hm.imshow(mat[order, :], cmap=cmap, vmin=-2.8, vmax=2.8,
                      aspect="auto", interpolation="nearest")
    ax_hm.set_xticks(np.arange(8))
    ax_hm.set_xticklabels(xlabels, fontsize=5.1 if rotate_x else 5.5, fontfamily="Arial",
                          rotation=32 if rotate_x else 0, ha="right" if rotate_x else "center")
    ax_hm.set_yticks(np.arange(10))
    ax_hm.set_yticklabels([ylabels[i] for i in order], fontsize=5.5, fontfamily="Arial")
    ax_hm.yaxis.tick_right()
    ax_hm.tick_params(length=0, pad=1.8)
    ax_hm.set_xticks(np.arange(-0.5, 8, 1), minor=True)
    ax_hm.set_yticks(np.arange(-0.5, 10, 1), minor=True)
    ax_hm.grid(which="minor", color="white", linewidth=0.52)
    ax_hm.tick_params(which="minor", bottom=False, left=False, right=False)
    for sp in ax_hm.spines.values():
        sp.set_visible(False)

    cb = fig.colorbar(im, cax=cax)
    cb.set_ticks([-2, -1, 0, 1, 2])
    cb.ax.tick_params(labelsize=5.8, width=0.5, length=1.8, pad=1.6)
    cb.outline.set_linewidth(0.55)

def draw_surface(fig, ax, cax, cmap, layout, xlabel, ylabel, cb_label):
    u = np.linspace(-3.0, 3.0, 58)
    v = np.linspace(-3.0, 3.0, 58)
    X, Y = np.meshgrid(u, v)
    if layout == "A":
        Z = (0.72 * np.exp(-0.28 * ((X - 0.8) ** 2 + (Y - 0.5) ** 2))
             + 0.45 * np.exp(-0.35 * ((X + 1.2) ** 2 + (Y + 0.8) ** 2))
             + 0.14 * np.sin(X) * np.cos(Y))
        zmin, zmax, zoff = -0.25, 1.0, -0.25
        zticks, cbticks = [0.0, 0.5, 1.0], [0.0, 0.25, 0.5, 0.75, 1.0]
        vmin = 0.0
    else:
        Z = (3.2 * np.exp(-0.32 * ((X - 0.7) ** 2 + (Y - 0.6) ** 2))
             - 2.6 * np.exp(-0.32 * ((X + 0.9) ** 2 + (Y + 0.7) ** 2))
             + 0.45 * np.sin(0.9 * X) * np.cos(0.9 * Y))
        zmin, zmax, zoff = -3.8, 3.8, -3.8
        zticks, cbticks = [-3, 0, 3], [-3, -1.5, 0, 1.5, 3]
        vmin = zmin

    surf = ax.plot_surface(
        X, Y, Z, cmap=cmap, edgecolor="none", antialiased=True,
        alpha=0.95, rstride=2, cstride=2, vmin=vmin, vmax=zmax
    )
    ax.contourf(X, Y, Z, zdir="z", offset=zoff, cmap=cmap, levels=15, alpha=0.55)
    ax.set_zlim(zmin, zmax)
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_xticks([-3, 0, 3])
    ax.set_yticks([-3, 0, 3])
    ax.set_zticks(zticks)
    ax.tick_params(axis="x", labelsize=5.4, pad=-4.2)
    ax.tick_params(axis="y", labelsize=5.4, pad=-4.2)
    ax.tick_params(axis="z", labelsize=5.4, pad=-3.6)
    ax.set_xlabel(xlabel, fontsize=6.2, fontfamily="Arial", labelpad=-9.5)
    ax.set_ylabel(ylabel, fontsize=6.2, fontfamily="Arial", labelpad=-9.5)
    ax.view_init(elev=27, azim=-48)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.fill = False
        axis.pane.set_edgecolor("#E5E7EB")
        axis.pane.set_linewidth(0.48)
        axis._axinfo["grid"]["color"] = "#E5E7EB"
        axis._axinfo["grid"]["linewidth"] = 0.42
    cb = fig.colorbar(surf, cax=cax)
    cb.set_ticks(cbticks)
    cb.ax.tick_params(labelsize=5.7, width=0.5, length=1.7, pad=1.5)
    cb.outline.set_linewidth(0.55)
    cb.set_label(cb_label, fontsize=6.3, fontfamily="Arial", labelpad=2.8)

# ---------------------------------------------------------------------------
# Theme-specific Panel b & Panel e simulated ecological curves
# ---------------------------------------------------------------------------
def draw_theme_a_b(ax, colors, theme_short):
    if theme_short == "forest_flux":
        t = np.linspace(0, 24, 180)
        labels = ["Boreal", "Temp", "SubT", "Trop", "Mixed"]
        amps = [23, 19, 15, 11, 8.5]
        bases = [6.2, 5.2, 4.4, 3.6, 2.8]
        for i, (A, B) in enumerate(zip(amps, bases)):
            y = B - A * np.exp(-0.5 * ((t - 12.2) / 3.1) ** 2)
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.35, label=labels[i])
            ax.fill_between(t, y - 0.9, y + 0.9, color=c, alpha=0.12)
        ax.axhline(0, color="#4B5563", lw=0.75, ls="--")
        ax.set_xlim(0, 24)
        ax.set_xticks([0, 6, 12, 18, 24])
        ax.set_ylim(-20, 17)
        ax.set_xlabel("Time of day (h)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"NEE ($\mu$mol m$^{-2}$ s$^{-1}$)", fontsize=6.9, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper right", frameon=False, fontsize=5.6, ncol=3,
                  columnspacing=0.6, handlelength=1.1, handletextpad=0.25, borderaxespad=0.25)
    elif theme_short == "wetland_ghg":
        t = np.linspace(0, 48, 240)
        labels = ["MF", "LM", "HM", "SW", "UP"]
        amps = [1.0, 0.78, 0.56, 0.38, 0.22]
        for i, a in enumerate(amps):
            y = 1.2 + 12.5 * a * (0.85 * np.exp(-0.5 * ((t - 10.5) / 3.8) ** 2)
                                  + 1.0 * np.exp(-0.5 * ((t - 23.0) / 4.2) ** 2))
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.35, label=labels[i])
            ax.fill_between(t, 0, y, color=c, alpha=0.11)
        ax.set_xlim(0, 48)
        ax.set_xticks([0, 12, 24, 36, 48])
        ax.set_ylim(0, 16.5)
        ax.set_xlabel("Tidal cycle (h)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"CH$_4$ (nmol m$^{-2}$ s$^{-1}$)", fontsize=6.9, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper right", frameon=False, fontsize=5.8, handlelength=1.2)
    elif theme_short == "agro_nitrogen":
        t = np.linspace(0.15, 21, 200)
        labels = ["Urea", "UAN", "CRU", "UI", "BC"]
        peaks = [(1.0, 2.8, 0.62), (0.78, 3.3, 0.60), (0.52, 4.4, 0.65),
                 (0.36, 3.9, 0.62), (0.22, 4.8, 0.70)]
        for i, (sc, mu, sg) in enumerate(peaks):
            y = 7.2 * sc * np.exp(-0.5 * ((np.log(t) - np.log(mu)) / sg) ** 2)
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.35, label=labels[i])
            ax.fill_between(t, 0, y, color=c, alpha=0.12)
        ax.set_xlim(0, 21)
        ax.set_xticks([0, 5, 10, 15, 20])
        ax.set_ylim(0, 8.8)
        ax.set_xlabel("Days after N (d)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"NH$_3$ (kg N ha$^{-1}$ d$^{-1}$)", fontsize=6.6, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper right", frameon=False, fontsize=5.8, handlelength=1.2)
    elif theme_short == "biodiversity_traits":
        el = np.linspace(0.2, 3.8, 200)
        labels = ["Tree", "Shrub", "Herb", "Fern", "Moss"]
        specs = [(58, 1.55, 0.75), (45, 1.75, 0.72), (37, 1.90, 0.80),
                 (28, 1.45, 0.68), (21, 2.15, 0.76)]
        for i, (A, mu, sd) in enumerate(specs):
            y = 4.0 + A * np.exp(-0.5 * ((el - mu) / sd) ** 2)
            c = colors[i % len(colors)]
            ax.plot(el, y, color=c, lw=1.35, label=labels[i])
            ax.fill_between(el, 0, y, color=c, alpha=0.11)
        ax.set_xlim(0.2, 3.8)
        ax.set_ylim(0, 80)
        ax.set_xlabel("Elevation (km)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Richness (sp.)", fontsize=7.0, fontfamily="Arial", labelpad=1.8)
        ax.legend(loc="upper right", frameon=False, fontsize=5.7, handlelength=1.2, ncol=2,
                  columnspacing=0.6)
    else:  # dryland_ecohydrology
        t = np.linspace(0, 96, 220)
        labels = ["5 mm", "10 mm", "20 mm", "35 mm", "50 mm"]
        amps = [0.34, 0.50, 0.68, 0.84, 1.0]
        for i, a in enumerate(amps):
            y = 0.7 + 7.2 * a * (t / 9.5) * np.exp(1.0 - t / 9.5)
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.35, label=labels[i])
            ax.fill_between(t, 0, y, color=c, alpha=0.11)
        ax.set_xlim(0, 96)
        ax.set_xticks([0, 24, 48, 72, 96])
        ax.set_ylim(0, 9.6)
        ax.set_xlabel("Time post-rain (h)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"R$_s$ ($\mu$mol m$^{-2}$ s$^{-1}$)", fontsize=6.9, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper right", frameon=False, fontsize=5.7, handlelength=1.2)
    style_cartesian(ax)

def draw_theme_a_e(ax, colors, theme_short):
    markers = ["o", "s", "^", "D", "v"]
    if theme_short == "forest_flux":
        par = np.linspace(0, 2000, 180)
        pm = np.array([0, 150, 350, 650, 1000, 1400, 1800], dtype=float)
        labels = ["Boreal", "Temp", "SubT", "Trop", "Mixed"]
        specs = [(24, 0.055), (20, 0.048), (16, 0.040), (12.5, 0.036), (9.5, 0.030)]
        for i, (gmax, alpha) in enumerate(specs):
            y = (alpha * par * gmax) / (alpha * par + gmax)
            ym = (alpha * pm * gmax) / (alpha * pm + gmax)
            err = 0.45 + 0.045 * ym
            c = colors[i % len(colors)]
            ax.plot(par, y, color=c, lw=1.3)
            ax.errorbar(pm, ym, yerr=err, fmt=markers[i], markersize=3.0, color=c,
                        ecolor=c, elinewidth=0.72, capsize=1.5, markeredgecolor="white",
                        markeredgewidth=0.3, label=labels[i])
        ax.set_xlim(-50, 2050)
        ax.set_xticks([0, 500, 1000, 1500, 2000])
        ax.set_ylim(0, 29.5)
        ax.set_xlabel(r"PAR ($\mu$mol m$^{-2}$ s$^{-1}$)", fontsize=6.9, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"GPP ($\mu$mol m$^{-2}$ s$^{-1}$)", fontsize=6.9, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper left", frameon=False, fontsize=5.6, ncol=2,
                  columnspacing=0.65, handletextpad=0.3)
    elif theme_short == "wetland_ghg":
        t = np.linspace(0, 360, 180)
        tm = np.array([0, 30, 75, 135, 200, 280, 360], dtype=float)
        labels = ["MF", "LM", "HM", "SW", "UP"]
        ks = [0.0042, 0.0065, 0.0092, 0.0128, 0.0175]
        for i, k in enumerate(ks):
            y = 18 + 82 * np.exp(-k * t)
            ym = 18 + 82 * np.exp(-k * tm)
            err = 2.0 + 0.03 * ym
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.3)
            ax.errorbar(tm, ym, yerr=err, fmt=markers[i], markersize=3.0, color=c,
                        ecolor=c, elinewidth=0.72, capsize=1.5, markeredgecolor="white",
                        markeredgewidth=0.3, label=labels[i])
        ax.set_xlim(-10, 375)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.set_ylim(0, 122)
        ax.set_xlabel("Incubation time (d)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Mass remaining (%)", fontsize=7.0, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper right", frameon=False, fontsize=5.7, ncol=2, columnspacing=0.6)
    elif theme_short == "agro_nitrogen":
        t = np.linspace(0, 30, 180)
        tm = np.array([0, 3, 6, 10, 15, 22, 30], dtype=float)
        labels = ["Urea", "UAN", "CRU", "UI", "BC"]
        specs = [(26, 0.16), (21, 0.14), (15, 0.11), (10.5, 0.12), (6.8, 0.10)]
        for i, (A, k) in enumerate(specs):
            y = A * (1 - np.exp(-k * t))
            ym = A * (1 - np.exp(-k * tm))
            err = 0.6 + 0.05 * ym
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.3)
            ax.errorbar(tm, ym, yerr=err, fmt=markers[i], markersize=3.0, color=c,
                        ecolor=c, elinewidth=0.72, capsize=1.5, markeredgecolor="white",
                        markeredgewidth=0.3, label=labels[i])
        ax.set_xlim(-1, 31)
        ax.set_xticks([0, 6, 12, 18, 24, 30])
        ax.set_ylim(0, 34)
        ax.set_xlabel("Time after N (d)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"Cum. NH$_3$ (% N)", fontsize=7.0, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper left", frameon=False, fontsize=5.6, ncol=2, columnspacing=0.65)
    elif theme_short == "biodiversity_traits":
        t = np.linspace(0, 48, 180)
        tm = np.array([0, 4, 10, 18, 28, 38, 48], dtype=float)
        labels = ["Trop", "SubT", "Temp", "Bor", "Alp"]
        specs = [(92, 0.075), (74, 0.070), (56, 0.068), (38, 0.062), (24, 0.058)]
        for i, (A, k) in enumerate(specs):
            y = A * (1 - np.exp(-k * t))
            ym = A * (1 - np.exp(-k * tm))
            err = 1.8 + 0.04 * ym
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.3)
            ax.errorbar(tm, ym, yerr=err, fmt=markers[i], markersize=3.0, color=c,
                        ecolor=c, elinewidth=0.72, capsize=1.5, markeredgecolor="white",
                        markeredgewidth=0.3, label=labels[i])
        ax.set_xlim(-1.5, 50)
        ax.set_ylim(0, 120)
        ax.set_xlabel("Sampled plots (n)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Species count", fontsize=7.0, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper left", frameon=False, fontsize=5.6, ncol=2, columnspacing=0.65)
    else:  # dryland_ecohydrology
        t = np.linspace(0, 48, 180)
        tm = np.array([0, 4, 10, 18, 28, 38, 48], dtype=float)
        labels = ["Shrub", "Grass", "Crust", "Semi", "Bare"]
        specs = [(86, 0.078), (70, 0.068), (52, 0.062), (37, 0.054), (22, 0.048)]
        for i, (A, k) in enumerate(specs):
            y = A * (1 - np.exp(-k * t))
            ym = A * (1 - np.exp(-k * tm))
            err = 1.8 + 0.045 * ym
            c = colors[i % len(colors)]
            ax.plot(t, y, color=c, lw=1.3)
            ax.errorbar(tm, ym, yerr=err, fmt=markers[i], markersize=3.0, color=c,
                        ecolor=c, elinewidth=0.72, capsize=1.5, markeredgecolor="white",
                        markeredgewidth=0.3, label=labels[i])
        ax.set_xlim(-1.5, 50)
        ax.set_ylim(0, 118)
        ax.set_xlabel("Time (min)", fontsize=7.2, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Infiltration (mm)", fontsize=7.0, fontfamily="Arial", labelpad=1.6)
        ax.legend(loc="upper left", frameon=False, fontsize=5.6, ncol=2, columnspacing=0.65)
    style_cartesian(ax)

def draw_theme_b_b(ax, colors, theme_short):
    if theme_short == "soil_microbiome":
        x = np.linspace(400, 2000, 320)
        labels = ["Hor. O", "Hor. A", "Hor. B", "Hor. C"]
        peaks = [(760, 90, 1.0), (1030, 105, 0.80), (1380, 110, 0.56), (1620, 85, 0.42)]
        for i, a in enumerate([1.0, 0.78, 0.56, 0.36]):
            y = np.zeros_like(x)
            for p0, w, h in peaks:
                y += h * a * np.exp(-0.5 * ((x - (p0 + i * 18)) / w) ** 2)
            c = colors[i % len(colors)]
            ax.plot(x, y, color=c, lw=1.35, label=labels[i])
            ax.fill_between(x, 0, y, color=c, alpha=0.13)
        ax.set_xlim(400, 2000)
        ax.set_ylim(0, 1.24)
        ax.set_xlabel(r"Wavenumber (cm$^{-1}$)", fontsize=7.1, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Absorbance (a.u.)", fontsize=7.0, fontfamily="Arial", labelpad=1.8)
        ax.legend(loc="upper right", frameon=False, fontsize=5.8, handlelength=1.2)
    elif theme_short == "urban_cooling":
        d = np.linspace(0, 600, 200)
        labels = ["Forest", "Large", "Rib", "Pocket"]
        specs = [(4.3, 195), (3.4, 155), (2.4, 125), (1.5, 95)]
        for i, (A, L) in enumerate(specs):
            y = 0.25 + A * np.exp(-d / L)
            c = colors[i % len(colors)]
            ax.plot(d, y, color=c, lw=1.4, label=labels[i])
            ax.fill_between(d, y - 0.16, y + 0.16, color=c, alpha=0.14)
        ax.set_xlim(0, 600)
        ax.set_ylim(0, 5.1)
        ax.set_xlabel("Distance from park (m)", fontsize=7.0, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"$\Delta$LST (°C)", fontsize=7.0, fontfamily="Arial", labelpad=1.8)
        ax.legend(loc="upper right", frameon=False, fontsize=5.8, handlelength=1.2)
    elif theme_short == "remote_sensing_sif":
        wl = np.linspace(400, 900, 260)
        labels = ["Broad", "Conif", "Crop", "Shrub"]
        nir = [0.55, 0.44, 0.37, 0.29]
        green = [0.11, 0.08, 0.13, 0.09]
        for i in range(4):
            vis = 0.04 + (green[i] - 0.04) * np.exp(-0.5 * ((wl - 550) / 36) ** 2)
            edge = nir[i] / (1.0 + np.exp(-(wl - 715) / 14.0))
            y = vis + edge * (1.0 - 0.05 * np.exp(-0.5 * ((wl - 820) / 60) ** 2))
            c = colors[i % len(colors)]
            ax.plot(wl, y, color=c, lw=1.4, label=labels[i])
            ax.fill_between(wl, 0, y, color=c, alpha=0.11)
        ax.set_xlim(400, 900)
        ax.set_ylim(0, 0.72)
        ax.set_xlabel("Wavelength (nm)", fontsize=7.1, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Reflectance", fontsize=7.0, fontfamily="Arial", labelpad=1.8)
        # Legend placed cleanly over low visible band (400-650 nm)
        ax.legend(loc="upper left", frameon=False, fontsize=5.8, handlelength=1.2)
    elif theme_short == "aquatic_plankton":
        wl = np.linspace(380, 720, 260)
        labels = ["Diatom", "Dino", "Cyano", "Pico"]
        specs = [(440, 485, 675, 1.0), (448, 500, 672, 0.80),
                 (438, 620, 678, 0.62), (445, 478, 674, 0.44)]
        for i, (p1, p2, p3, sc) in enumerate(specs):
            y = sc * (0.95 * np.exp(-0.5 * ((wl - p1) / 26) ** 2)
                      + 0.42 * np.exp(-0.5 * ((wl - p2) / 32) ** 2)
                      + 0.48 * np.exp(-0.5 * ((wl - p3) / 15) ** 2))
            c = colors[i % len(colors)]
            ax.plot(wl, y, color=c, lw=1.4, label=labels[i])
            ax.fill_between(wl, 0, y, color=c, alpha=0.12)
        ax.set_xlim(380, 720)
        ax.set_ylim(0, 1.20)
        ax.set_xlabel("Wavelength (nm)", fontsize=7.1, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel(r"a$_{ph}$ (m$^{-1}$)", fontsize=7.0, fontfamily="Arial", labelpad=1.8)
        ax.legend(loc="upper right", frameon=False, fontsize=5.8, handlelength=1.2)
    else:  # global_change_meta
        yr = np.linspace(1, 15, 160)
        labels = ["eCO2", "Warm", "+N", "Comb"]
        specs = [(0.38, 0.14, 0.18), (0.31, 0.22, 0.10),
                 (0.24, 0.08, 0.20), (0.45, 0.17, 0.23)]
        for i, (a0, k, asym) in enumerate(specs):
            y = asym + (a0 - asym) * np.exp(-k * (yr - 1))
            c = colors[i % len(colors)]
            ax.plot(yr, y, color=c, lw=1.4, label=labels[i])
            ax.fill_between(yr, y - 0.028, y + 0.028, color=c, alpha=0.14)
        ax.set_xlim(1, 15)
        ax.set_ylim(0.0, 0.56)
        ax.set_xticks([1, 4, 7, 10, 13, 15])
        ax.set_xlabel("Experiment time (yr)", fontsize=7.1, fontfamily="Arial", labelpad=2.2)
        ax.set_ylabel("Effect size (lnRR)", fontsize=7.0, fontfamily="Arial", labelpad=1.8)
        ax.legend(loc="upper right", frameon=False, fontsize=5.7, ncol=2, columnspacing=0.6)
    style_cartesian(ax)

# ---------------------------------------------------------------------------
# Theme Panel Titles & Metadata Lookup
# ---------------------------------------------------------------------------
THEME_SPECS = {
    "forest_flux": {
        "titles": [("a", "Flux site ordination"), ("b", "Diurnal NEE dynamics"), ("c", "Footprint wind rose"),
                   ("d", "Sap flux density"), ("e", "Light-response curves"), ("f", "Seasonal C budget"),
                   ("g", "Phenology GPP clock"), ("h", "Eddy footprint contour"), ("i", "GPP–T–VPD surface")],
        "pca": ("PC1 (38.4%)", "PC2 (24.7%)"),
        "v_x": ["BF", "TF", "SF", "TR", "MF"], "v_y": r"J$_s$ (z-score)",
        "bar_x": ["Spr", "Sum", "Aut"], "bar_g": ["GPP", "Reco", "NEP", "ET", "WUE"], "bar_y": "Flux (a.u.)",
        "rad": "GPP", "pc_cb": "Weight", "s3": ("Air T", "VPD", "GPP (a.u.)"),
    },
    "wetland_ghg": {
        "titles": [("a", "Wetland ordination"), ("b", "Tidal CH4 pulse"), ("c", "Tidal flow rose"),
                   ("d", "Redox potential Eh"), ("e", "Litter mass remaining"), ("f", "Annual GHG balance"),
                   ("g", "Monthly hydroperiod"), ("h", "Estuary salinity field"), ("i", "CH4–WTD–Temp surface")],
        "pca": ("PC1 (35.1%)", "PC2 (23.8%)"),
        "v_x": ["MF", "LM", "HM", "SW", "UP"], "v_y": "Eh (z-score)",
        "bar_x": ["Nat", "Res", "Deg"], "bar_g": ["CH4", "CO2", "N2O", "DOC", "GPP"], "bar_y": "Flux (a.u.)",
        "rad": "WTD", "pc_cb": "Salinity", "s3": ("WTD", "Temp", r"CH$_4$ (a.u.)"),
    },
    "agro_nitrogen": {
        "titles": [("a", "Cropping system PCA"), ("b", "Post-urea NH3 flux"), ("c", "NH3 dispersion rose"),
                   ("d", "N use efficiency"), ("e", "Cumulative NH3 loss"), ("f", "Reactive N pathways"),
                   ("g", "Agro-zone N budget"), ("h", "Downwind NH3 plume"), ("i", "NH3–pH–Temp surface")],
        "pca": ("PC1 (36.2%)", "PC2 (22.4%)"),
        "v_x": ["CK", "Urea", "CRU", "UI", "BC"], "v_y": "NUE (z-score)",
        "bar_x": ["Wheat", "Rice", "Maize"], "bar_g": ["NH3", "N2O", "NO3", "Nup", "Rem"], "bar_y": "N loss (a.u.)",
        "rad": "NUE", "pc_cb": "Conc.", "s3": ("pH", "Temp", r"NH$_3$ (a.u.)"),
    },
    "biodiversity_traits": {
        "titles": [("a", "Leaf trait space"), ("b", "Elevational richness"), ("c", "Seed dispersal azimuth"),
                   ("d", "Specific leaf area"), ("e", "Species accumulation"), ("f", "Beta-diversity split"),
                   ("g", "Clade trait richness"), ("h", "Canopy gap fraction"), ("i", "FD–PD–Biomass surface")],
        "pca": ("LES1 (42.1%)", "LES2 (21.6%)"),
        "v_x": ["HB", "DC", "EV", "CN", "LN"], "v_y": "SLA (z-score)",
        "bar_x": ["Total", "Turn", "Nest"], "bar_g": ["Trop", "SubT", "Temp", "Bor", "Alp"], "bar_y": "Diversity (a.u.)",
        "rad": "FD", "pc_cb": "Gap frac.", "s3": ("FD", "PD", "Biomass"),
    },
    "dryland_ecohydrology": {
        "titles": [("a", "Aridity gradient PCA"), ("b", "Rain-pulse soil resp."), ("c", "Aeolian transport rose"),
                   ("d", "Root:shoot allocation"), ("e", "Soil water infiltration"), ("f", "ANPP & BNPP budget"),
                   ("g", "Watershed WUE radial"), ("h", "Shrub fertile island"), ("i", "WUE–MAP–Grazing")],
        "pca": ("PC1 (37.9%)", "PC2 (25.3%)"),
        "v_x": ["G0", "G3", "G8", "G15", "G25"], "v_y": "R:S (z-score)",
        "bar_x": ["Wet", "Norm", "Dry"], "bar_g": ["ANPP", "BNPP", "ET", "WUE", "SOC"], "bar_y": "Index (a.u.)",
        "rad": "WUE", "pc_cb": "SOC idx", "s3": ("MAP", "Graze", "WUE (a.u.)"),
    },
    "soil_microbiome": {
        "titles": [("a", "Bray-Curtis PCoA"), ("b", "SOM FTIR spectra"), ("c", "Differential ASV volcano"),
                   ("d", "Enzyme kinetics"), ("e", "Depth SOC ridges"), ("f", "Horizon enzyme activity"),
                   ("g", "SOC vs microbial C"), ("h", "Guild-soil heatmap"), ("i", "Rs–Temp–Moisture")],
        "pca": ("PCoA1 (36.8%)", "PCoA2 (21.5%)"),
        "volc": (r"$\mathrm{log}_2$ fold change", r"$-\mathrm{log}_{10}$(FDR)"),
        "dose": (["BG", "NAG", "LAP", "AP"], r"Substrate ($\mu$M)", "Activity (a.u.)"),
        "ridge": (["80-100", "60-80", "40-60", "20-40", "10-20", "0-10"], r"SOC ($\mathrm{log}_2$ g kg$^{-1}$)"),
        "bar_x": ["Hor. O", "Hor. A", "Hor. B", "Hor. C"], "bar_g": ["BG", "NAG", "LAP", "AP"], "bar_y": "Activity (a.u.)",
        "assoc": (r"SOC (g kg$^{-1}$)", r"MBC (10$^2$ mg kg$^{-1}$)"),
        "hm": (["pH", "SOC", "TN", "TP", "CN", "NH4", "NO3", "SWC"], [f"ASV {i+1}" for i in range(10)], True),
        "s3": ("Temp", "WFPS", r"$\Delta$R$_s$ (a.u.)"),
    },
    "urban_cooling": {
        "titles": [("a", "Urban park typology"), ("b", "Park cooling decay"), ("c", "Heat-equity volcano"),
                   ("d", "LAI cooling efficiency"), ("e", "Zone NAI density ridges"), ("f", "Seasonal PM2.5 removal"),
                   ("g", "Canopy cover vs ΔLST"), ("h", "Form-climate heatmap"), ("i", "PCI–Area–NDVI surface")],
        "pca": ("PC1 (39.5%)", "PC2 (20.4%)"),
        "volc": (r"$\mathrm{log}_2$ ratio", r"$-\mathrm{log}_{10}$(p value)"),
        "dose": (["Forest", "Large", "Rib", "Pocket"], "Canopy index (scaled)", r"$\Delta$LST (a.u.)"),
        "ridge": (["CBD", "Road", "Res", "Riv", "Park", "SubF"], r"NAI ($\mathrm{log}_2$ scaled)"),
        "bar_x": ["Spr", "Sum", "Aut", "Win"], "bar_g": ["Forest", "Large", "Rib", "Pocket"], "bar_y": "Removal (a.u.)",
        "assoc": ("Canopy (10%)", r"$\Delta$LST (°C)"),
        "hm": (["LST", "AirT", "RH", "PM25", "O3", "NAI", "Wind", "SVF"], [f"UF {i+1}" for i in range(10)], True),
        "s3": ("Area", "NDVI", r"$\Delta$LST (a.u.)"),
    },
    "remote_sensing_sif": {
        "titles": [("a", "Biome spectral PCA"), ("b", "Canopy reflectance"), ("c", "Greening trend volcano"),
                   ("d", "SIF–LAI saturation"), ("e", "Latitudinal SOS ridges"), ("f", "Sensor GPP benchmark"),
                   ("g", "SIF vs tower GPP"), ("h", "VI-trait cluster map"), ("i", "NIRv–LAI–SZA surface")],
        "pca": ("PC1 (44.2%)", "PC2 (19.6%)"),
        "volc": ("Trend slope (scaled)", r"$-\mathrm{log}_{10}$(p value)"),
        "dose": (["Broad", "Conif", "Crop", "Shrub"], "LAI (scaled)", "SIF (a.u.)"),
        "ridge": (["20°N", "30°N", "40°N", "50°N", "60°N", "70°N"], "SOS anomaly (d)"),
        "bar_x": ["Spr", "Sum", "Aut", "Win"], "bar_g": ["TROP", "OCO2", "GOME", "MOD"], "bar_y": "GPP (a.u.)",
        "assoc": ("SIF (a.u.)", r"GPP (g C m$^{-2}$ d$^{-1}$)"),
        "hm": ([f"S{i+1}" for i in range(8)],
               ["NDVI", "EVI", "NIRv", "SIF", "PRI", "CCI", "NDWI", "LSWI", "FPAR", "LAI"], False),
        "s3": ("LAI", "SZA", "NIRv (a.u.)"),
    },
    "aquatic_plankton": {
        "titles": [("a", "Water-mass PCA"), ("b", "Pigment absorption"), ("c", "Bloom taxa volcano"),
                   ("d", "Nutrient uptake curves"), ("e", "Depth Chl-a ridges"), ("f", "Seasonal trophic mass"),
                   ("g", "N:P index vs Chl-a"), ("h", "Plankton-env heatmap"), ("i", "PP–PAR–SST surface")],
        "pca": ("PC1 (40.1%)", "PC2 (22.0%)"),
        "volc": (r"$\mathrm{log}_2$ fold change", r"$-\mathrm{log}_{10}$(FDR)"),
        "dose": (["Diatom", "Dino", "Cyano", "Pico"], r"NO$_3^-$ ($\mu$M)", "Uptake (a.u.)"),
        "ridge": (["100m", "75m", "50m", "30m", "15m", "5m"], "Chl-a (z-score)"),
        "bar_x": ["Spr", "Sum", "Aut", "Win"], "bar_g": ["Diatom", "Dino", "Cyano", "Pico"], "bar_y": "Biomass (a.u.)",
        "assoc": ("Nutrient index", r"Chl-a ($\mu$g L$^{-1}$)"),
        "hm": (["SST", "Sal", "DO", "NO3", "PO4", "Si", "MLD", "PAR"], [f"Tax {i+1}" for i in range(10)], True),
        "s3": ("PAR", "SST", "PP (a.u.)"),
    },
    "global_change_meta": {
        "titles": [("a", "Global synthesis PCA"), ("b", "Multi-year acclimation"), ("c", "Meta-analysis volcano"),
                   ("d", "Warming gradient curves"), ("e", "Biome lnRR posteriors"), ("f", "Factorial interaction"),
                   ("g", "MAT vs warming effect"), ("h", "Driver-response map"), ("i", "eCO2 × ΔT interaction")],
        "pca": ("PC1 (37.4%)", "PC2 (23.1%)"),
        "volc": ("Effect lnRR (scaled)", r"$-\mathrm{log}_{10}$(p value)"),
        "dose": (["eCO2", "Warm", "+N", "Comb"], r"$\Delta$T gradient (scaled)", "Response (a.u.)"),
        "ridge": (["Tund", "Dry", "Bor", "Temp", "SubT", "Trop"], "Posterior lnRR"),
        "bar_x": ["GPP", "NPP", "Rs", "SOC"], "bar_g": ["eCO2", "Warm", "+N", "Comb"], "bar_y": "Response (a.u.)",
        "assoc": ("MAT index", "Effect (a.u.)"),
        "hm": (["eCO2", "+T", "-P", "+P", "+N", "AddP", "Fire", "Graz"], [f"Var {i+1}" for i in range(10)], True),
        "s3": ("eCO2", r"$\Delta$T", "lnRR (a.u.)"),
    },
}

# ---------------------------------------------------------------------------
# Worker: render one card
# ---------------------------------------------------------------------------
def render_one_card(p):
    init_mpl()
    rng = np.random.default_rng(10000 + p["id"] * 37)
    out_path = os.path.join(ROOT, p["card_path"])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    fig = plt.figure(figsize=(10.0, 12.6), dpi=180, facecolor="white")
    draw_header(fig, p)

    series = p["series"]
    primary = series[0]
    cmap = LinearSegmentedColormap.from_list(p["slug"], p["cmap_stops"], N=256)
    spec = THEME_SPECS[p["theme_short"]]
    layout = p["layout"]

    for idx, (let, ttl) in enumerate(spec["titles"]):
        draw_badge(fig, idx // 3, idx % 3, let, ttl, primary)

    def rect(r, c):
        return [COL_LEFTS[c], ROW_BOTTOMS[r], PANEL_W, PANEL_H]

    if layout == "A":
        n_grp = len(series)
        draw_pca(fig.add_axes(rect(0, 0)), series, rng, min(5, n_grp), *spec["pca"])
        draw_theme_a_b(fig.add_axes(rect(0, 1)), series, p["theme_short"])
        draw_polar_rose(fig.add_axes([COL_LEFTS[2], ROW_BOTTOMS[0] - 0.008, PANEL_W, PANEL_H - 0.002],
                                     projection="polar"), series, rng, mode="wind")
        draw_violin(fig.add_axes(rect(1, 0)), series, rng, spec["v_x"], spec["v_y"])
        draw_theme_a_e(fig.add_axes(rect(1, 1)), series, p["theme_short"])
        draw_grouped_bars(fig.add_axes(rect(1, 2)), series, spec["bar_x"],
                          spec["bar_g"][:min(5, n_grp)], spec["bar_y"], rng)
        draw_radial(fig.add_axes([COL_LEFTS[0], ROW_BOTTOMS[2] - 0.008, PANEL_W, PANEL_H - 0.002],
                                 projection="polar"), series, rng, spec["rad"])
        ax_pc = fig.add_axes([0.382, ROW_BOTTOMS[2] - 0.008, 0.195, PANEL_H - 0.002], projection="polar")
        cax_pc = fig.add_axes([0.598, ROW_BOTTOMS[2] + 0.006, 0.011, PANEL_H - 0.016])
        draw_polar_contour(fig, ax_pc, cax_pc, cmap, spec["pc_cb"])
        ax_3d = fig.add_axes([0.688, ROW_BOTTOMS[2] - 0.006, 0.214, PANEL_H + 0.010], projection="3d")
        cax_3d = fig.add_axes([0.922, ROW_BOTTOMS[2] + 0.006, 0.011, PANEL_H - 0.016])
        draw_surface(fig, ax_3d, cax_3d, cmap, "A", *spec["s3"])
    else:
        if len(series) >= 6:
            s4 = [series[0], series[1], series[4], series[5]]
            c_down, c_up = series[0], series[5]
        else:
            s4 = [series[0], series[1], series[2], series[4]]
            c_down, c_up = series[0], series[4]
        fill_cool = p["extras"][0]["hex"] if len(p["extras"]) >= 1 else None
        fill_warm = p["extras"][1]["hex"] if len(p["extras"]) >= 2 else None
        if p["code"] == "098":
            # 098 preserved scheme puts purple tint first, teal second
            fill_warm, fill_cool = p["extras"][0]["hex"], p["extras"][1]["hex"]

        draw_pca(fig.add_axes(rect(0, 0)), s4, rng, 4, *spec["pca"])
        draw_theme_b_b(fig.add_axes(rect(0, 1)), s4, p["theme_short"])
        draw_volcano(fig.add_axes(rect(0, 2)), c_down, c_up, rng, *spec["volc"])
        draw_dose_response(fig.add_axes(rect(1, 0)), s4, *spec["dose"],
                           fill_cool=fill_cool, fill_warm=fill_warm)
        draw_ridges(fig.add_axes(rect(1, 1)), series, *spec["ridge"])
        draw_grouped_bars(fig.add_axes(rect(1, 2)), s4, spec["bar_x"], spec["bar_g"],
                          spec["bar_y"], rng)
        draw_association(fig.add_axes(rect(2, 0)), series, rng, *spec["assoc"],
                         band_color=fill_cool)
        ax_dend = fig.add_axes([0.378, ROW_BOTTOMS[2], 0.032, PANEL_H])
        ax_hm = fig.add_axes([0.413, ROW_BOTTOMS[2], 0.146, PANEL_H])
        cax_hm = fig.add_axes([0.625, ROW_BOTTOMS[2] + 0.006, 0.011, PANEL_H - 0.016])
        draw_heatmap(fig, ax_dend, ax_hm, cax_hm, cmap, rng, *spec["hm"])
        ax_3d = fig.add_axes([0.688, ROW_BOTTOMS[2] - 0.006, 0.214, PANEL_H + 0.010], projection="3d")
        cax_3d = fig.add_axes([0.922, ROW_BOTTOMS[2] + 0.006, 0.011, PANEL_H - 0.016])
        draw_surface(fig, ax_3d, cax_3d, cmap, "B", *spec["s3"])

    fig.text(
        0.5, 0.014,
        f"示意模拟生态学数据  |  色盲区分度 ΔE 绿盲 {p['min_de_deutan']:.1f} / 红盲 {p['min_de_protan']:.1f}  |  主线白底对比度 {p['primary_wcag_white']:.2f}:1",
        ha="center", va="center", fontsize=8.0, fontfamily="Noto Serif SC", color="#6B7280"
    )
    fig.savefig(out_path, dpi=180, facecolor="white")
    plt.close(fig)
    return p["code"]

# ---------------------------------------------------------------------------
# Theme 2x5 Gallery Posters & Master 100-Swatch Directory Poster
# ---------------------------------------------------------------------------
def build_theme_posters(palettes):
    os.makedirs(OV_DIR, exist_ok=True)
    by_theme = {}
    for p in palettes:
        by_theme.setdefault(p["theme_id"], []).append(p)

    for theme_id, items in sorted(by_theme.items()):
        items = sorted(items, key=lambda x: x["id"])
        cols, rows = 2, 5
        tw, th = 700, 882
        pad, gx, gy = 36, 30, 32
        bg = (30, 34, 42)
        cw = pad * 2 + cols * tw + (cols - 1) * gx
        ch = pad * 2 + rows * th + (rows - 1) * gy
        canvas = Image.new("RGB", (cw, ch), bg)
        for idx, p in enumerate(items):
            r, c = divmod(idx, cols)
            img = Image.open(os.path.join(ROOT, p["card_path"])).convert("RGB").resize(
                (tw, th), Image.Resampling.LANCZOS
            )
            mask = Image.new("L", (tw, th), 0)
            ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (tw - 1, th - 1)], radius=20, fill=255)
            canvas.paste(img, (pad + c * (tw + gx), pad + r * (th + gy)), mask)
        canvas.save(os.path.join(OV_DIR, f"{theme_id}.png"), optimize=True)

def build_master_swatch_poster(palettes):
    init_mpl()
    fig = plt.figure(figsize=(18.0, 28.0), dpi=160, facecolor="white")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header
    ax.plot([0.025, 0.975], [0.978, 0.978], color="#3B5B7E", lw=2.8)
    ax.text(0.5, 0.960, "100 套低饱和生态学科研配色总览", ha="center", va="center",
            fontsize=28, fontweight="bold", fontfamily="Noto Serif SC", color="#111827")
    ax.text(0.5, 0.941, "10 类模拟生态学研究主题  ·  全套经 Vienot 1999 红绿色觉模拟与白底对比度核验  ·  支持 Python 与 R 一键调用",
            ha="center", va="center", fontsize=12.5, fontfamily="Noto Serif SC", color="#4B5563")

    by_theme = {}
    for p in palettes:
        by_theme.setdefault(p["theme_id"], []).append(p)
    theme_ids = sorted(by_theme.keys())

    top_y = 0.916
    bot_y = 0.022
    col_x = [0.028, 0.512]
    col_w = 0.460
    block_gap = 0.014
    block_h = (top_y - bot_y - 4 * block_gap) / 5.0

    for t_idx, tid in enumerate(theme_ids):
        col = t_idx // 5
        row = t_idx % 5
        x0 = col_x[col]
        y_top = top_y - row * (block_h + block_gap)
        items = sorted(by_theme[tid], key=lambda x: x["id"])

        # Theme title bar
        t_head_h = 0.022
        head_bg = FancyBboxPatch(
            (x0, y_top - t_head_h), col_w, t_head_h,
            boxstyle="round,pad=0.0,rounding_size=0.004",
            facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=0.7
        )
        ax.add_patch(head_bg)
        ax.text(x0 + 0.010, y_top - t_head_h / 2.0,
                f"{t_idx+1:02d}  {items[0]['theme_zh']}  ({items[0]['theme_en']})",
                ha="left", va="center", fontsize=9.8, fontweight="bold",
                fontfamily="Noto Sans SC", color="#1E293B")

        rows_top = y_top - t_head_h - 0.005
        row_h = (block_h - t_head_h - 0.009) / 10.0

        for j, p in enumerate(items):
            ry_bot = rows_top - (j + 1) * row_h
            ry_mid = ry_bot + row_h / 2.0
            # Palette number + Chinese name
            ax.text(x0 + 0.006, ry_mid, f"{p['code']} {p['zh_name']}",
                    ha="left", va="center", fontsize=8.3, fontfamily="Noto Sans SC",
                    color="#1F2937")
            # Swatch strip
            sx0 = x0 + 0.118
            sw_total_w = 0.278
            sw_list = p["swatches"]
            ns = len(sw_list)
            sg = 0.003
            sw_w = (sw_total_w - (ns - 1) * sg) / ns
            sh = row_h * 0.72
            sy0 = ry_mid - sh / 2.0
            for k_idx, sw in enumerate(sw_list):
                xx = sx0 + k_idx * (sw_w + sg)
                ax.add_patch(FancyBboxPatch(
                    (xx, sy0), sw_w, sh,
                    boxstyle="round,pad=0.0,rounding_size=0.0018",
                    facecolor=sw["hex"], edgecolor="#CBD5E1", linewidth=0.45
                ))
            # Metrics on right
            ax.text(x0 + 0.404, ry_mid,
                    f"{ns}色 | ΔE {p['min_de_deutan']:.0f}/{p['min_de_protan']:.0f}",
                    ha="left", va="center", fontsize=6.6, fontfamily="Noto Sans SC", color="#475569")

    ax.text(0.5, 0.010,
            "注：右侧 ΔE 依次为绿色盲 / 红色盲模拟下主序列颜色之间的最小 CIE Lab 色差（全套均 >= 11.8；主线白底对比度 >= 6.04:1）",
            ha="center", va="center", fontsize=8.8, fontfamily="Noto Sans SC", color="#64748B")

    fig.savefig(os.path.join(OV_DIR, "master_100_swatches.png"), dpi=160, facecolor="white")
    plt.close(fig)

# ---------------------------------------------------------------------------
# README.md Generator (single source of truth from palettes_100.json)
# ---------------------------------------------------------------------------
def write_readme(palettes):
    by_theme = {}
    for p in palettes:
        by_theme.setdefault(p["theme_id"], []).append(p)

    de_n = [p["min_de_normal"] for p in palettes]
    de_d = [p["min_de_deutan"] for p in palettes]
    de_p = [p["min_de_protan"] for p in palettes]
    wc = [p["primary_wcag_white"] for p in palettes]
    new_sats = [p["max_hsv_sat"] for p in palettes if not p["preserved_seed"]]

    lines = [
        "# 100 套低饱和生态学科研配色方案（ecology-sci-palettes）",
        "",
        "收录 100 套互不重复的低饱和科研配色方案（编号 `001` 至 `100`），按 10 类模拟生态学研究主题分组，每套配有 1 张 9 联图展示卡片（1800 × 2268 px）、完整色值表及可直接调用的 Python 与 R 代码。",
        "",
        "## 核验汇总",
        "",
        "| 指标 | 结果 |",
        "|---|---|",
        f"| 配色总数与色块总数 | {len(palettes)} 套（{sum(len(p['swatches']) for p in palettes)} 个色块） |",
        f"| 正常视觉最小 pairwise 色差（ΔE） | 最小值 `{min(de_n):.1f}`，中位数 `{np.median(de_n):.1f}` |",
        f"| 绿色盲模拟最小色差（Vienot 1999） | 最小值 `{min(de_d):.1f}`，中位数 `{np.median(de_d):.1f}` |",
        f"| 红色盲模拟最小色差（Vienot 1999） | 最小值 `{min(de_p):.1f}`，中位数 `{np.median(de_p):.1f}` |",
        f"| 深色主线白底对比度（WCAG） | 最小值 `{min(wc):.2f}:1`，中位数 `{np.median(wc):.2f}:1` |",
        f"| 饱和度上限（HSV S） | 94 套新增方案全部 `<= {max(new_sats):.3f}`；保留的 `035 霜枫涧石` 主色 `#3B6289` 为 `0.569`（低彩度 `C* = 25.9`） |",
        "",
        "未测项目：尚未做实体黑白激光打印和 CMYK 印刷色域测试。若稿件要求黑白打印，多组曲线除了颜色外仍需同时区分线型或散点形状。",
        "",
        "## 总览海报",
        "",
        "![100 套低饱和生态学科研配色总览](overviews/master_100_swatches.png)",
        "",
        "## 快速调用",
        "",
        "### Python（matplotlib 与 seaborn）",
        "",
        "```python",
        "from palettes.ecology_palettes import get_palette, get_cmap, list_palettes",
        "",
        "# 支持按编号、三位字符串代码、中文名或英文代号查询",
        'colors = get_palette("001")          # 松烟青峦（5 色主序列）',
        'colors_all = get_palette("078", include_extras=True)  # 含填充色与热图零点',
        'cmap = get_cmap("霜枫涧石")           # 直接用于热图、等高线与三维曲面',
        "```",
        "",
        "### R（ggplot2）",
        "",
        "```r",
        'source("palettes/ecology_palettes.R")',
        "",
        'get_eco_palette("011")               # 远山苔原（6 色）',
        "# ggplot(df, aes(x, y, color = group)) + scale_color_eco(\"松烟青峦\")",
        "# ggplot(grid, aes(x, y, fill = z)) + scale_fill_eco(\"035\", discrete = FALSE)",
        "```",
        "",
        "## 10 类生态学研究主题与全部分色表",
        "",
    ]

    for t_idx, (tid, items) in enumerate(sorted(by_theme.items()), start=1):
        items = sorted(items, key=lambda x: x["id"])
        lines.append(f"### {t_idx:02d}. {items[0]['theme_zh']}（{items[0]['theme_en']}）")
        lines.append("")
        lines.append(f"![{items[0]['theme_zh']} 2x5 总览](overviews/{tid}.png)")
        lines.append("")
        lines.append("| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |")
        lines.append("|---|---|---|---|---|---:|---:|---|")
        for p in items:
            s_hex = " ".join(f"`{h}`" for h in p["series"])
            e_hex = " ".join(f"`{e['hex']}`" for e in p["extras"]) if p["extras"] else "-"
            lines.append(
                f"| `{p['code']}` | {p['zh_name']} | {p['chord_type']} | {s_hex} | {e_hex} | "
                f"{p['min_de_normal']:.1f} / {p['min_de_deutan']:.1f} / {p['min_de_protan']:.1f} | "
                f"{p['primary_wcag_white']:.2f}:1 | [查看]({p['card_path']}) |"
            )
        lines.append("")

    lines.extend([
        "## 目录说明",
        "",
        "- `palettes/palettes_100.json`：100 套配色的完整色值、CIE Lab/LCh、白底对比度与色差元数据。",
        "- `palettes/palettes_100.csv`：扁平表格（UTF-8 带 BOM，Excel 可直接打开）。",
        "- `palettes/ecology_palettes.py` 与 `palettes/ecology_palettes.R`：无外部依赖的 Python 和 R 调用文件。",
        "- `cards/`：100 张 9 联图高清展示卡片（模拟生态学数据，仅用于配色展示）。",
        "- `overviews/`：1 张 100 套总览海报和 10 张分主题 2×5 图库海报。",
        "- `scripts/`：配色求解器、并行绘图脚本和自动化检查脚本。",
        "",
        "## 许可协议",
        "",
        "采用 MIT 协议开源，见 [LICENSE](LICENSE)。",
        "",
    ])

    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    with open(PAL_JSON, "r", encoding="utf-8") as f:
        palettes = json.load(f)

    os.makedirs(CARDS_DIR, exist_ok=True)
    os.makedirs(OV_DIR, exist_ok=True)

    print(f"Rendering {len(palettes)} ecological 9-panel cards using 10 workers...")
    done = 0
    with ProcessPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(render_one_card, p) for p in palettes]
        for fut in as_completed(futs):
            fut.result()
            done += 1
            if done % 20 == 0 or done == len(palettes):
                print(f"  progress: {done}/{len(palettes)}")

    print("Building 10 theme gallery posters...")
    build_theme_posters(palettes)
    print("Building master 100-palette swatch directory poster...")
    build_master_swatch_poster(palettes)
    print("Writing README.md...")
    write_readme(palettes)
    print("Done.")

if __name__ == "__main__":
    main()
