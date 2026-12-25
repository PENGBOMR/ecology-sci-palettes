import csv
import json
import os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL_DIR = os.path.join(ROOT, "palettes")
os.makedirs(PAL_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Color science utilities (sRGB <-> linear RGB <-> XYZ <-> CIE L*a*b* / LCh)
# ---------------------------------------------------------------------------
M_XYZ_TO_RGB = np.array([
    [ 3.2404542, -1.5371385, -0.4985314],
    [-0.9692660,  1.8760108,  0.0415560],
    [ 0.0556434, -0.2040259,  1.0572252],
])
M_RGB_TO_XYZ = np.linalg.inv(M_XYZ_TO_RGB)
XYZ_W = np.array([0.95047, 1.00000, 1.08883])

# Vienot 1999 linear sRGB dichromat simulation matrices
M_DEUT = np.array([
    [0.367322, 0.860646, -0.227968],
    [0.280085, 0.672501,  0.047413],
    [-0.011820, 0.042940, 0.968881],
])
M_PROT = np.array([
    [0.152286, 1.052583, -0.204868],
    [0.114503, 0.786281,  0.099216],
    [-0.003882, -0.048116, 1.051998],
])

def hex_to_rgb255(h):
    h = h.lstrip("#")
    return [int(h[i:i+2], 16) for i in (0, 2, 4)]

def hex_to_srgb(h):
    return np.array(hex_to_rgb255(h), dtype=float) / 255.0

def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def lin_to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * (c ** (1.0 / 2.4)) - 0.055)

def srgb_to_lab(rgb):
    xyz = (M_RGB_TO_XYZ @ srgb_to_lin(rgb)) / XYZ_W
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16.0 / 116.0)
    return np.array([116.0 * f[1] - 16.0, 500.0 * (f[0] - f[1]), 200.0 * (f[1] - f[2])])

def lab_to_lch(lab):
    L, a, b = lab
    C = float(np.hypot(a, b))
    h = float(np.degrees(np.arctan2(b, a)) % 360.0)
    return float(L), C, h

def lch_to_hex(L, C, h_deg, max_sat=0.54, allow_soft_tint=False):
    rad = np.radians(h_deg % 360.0)
    a, b = C * np.cos(rad), C * np.sin(rad)
    fy = (L + 16.0) / 116.0
    fx = a / 500.0 + fy
    fz = fy - b / 200.0
    xyz = np.array([
        fx**3 if fx**3 > 0.008856 else (fx - 16.0 / 116.0) / 7.787,
        fy**3 if fy**3 > 0.008856 else (fy - 16.0 / 116.0) / 7.787,
        fz**3 if fz**3 > 0.008856 else (fz - 16.0 / 116.0) / 7.787,
    ]) * XYZ_W
    lin = M_XYZ_TO_RGB @ xyz
    if not allow_soft_tint:
        if np.any(lin < -0.002) or np.any(lin > 1.002):
            return None
    lin = np.clip(lin, 0.0, 1.0)
    srgb = lin_to_srgb(lin)
    rgb255 = np.clip(np.round(srgb * 255.0), 0, 255).astype(int)
    mx, mn = rgb255.max() / 255.0, rgb255.min() / 255.0
    sat = 0.0 if mx == 0.0 else (mx - mn) / mx
    if sat > max_sat:
        return None
    return "#{:02X}{:02X}{:02X}".format(*rgb255)

def hsv_sat(h):
    rgb = hex_to_srgb(h)
    mx, mn = float(rgb.max()), float(rgb.min())
    return 0.0 if mx == 0.0 else (mx - mn) / mx

def wcag_white(h):
    r, g, b = srgb_to_lin(hex_to_srgb(h))
    return float(1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05))

def min_de(cols, mat=None):
    labs = []
    for h in cols:
        rgb = hex_to_srgb(h)
        if mat is not None:
            rgb = lin_to_srgb(mat @ srgb_to_lin(rgb))
        labs.append(srgb_to_lab(rgb))
    return float(min(np.linalg.norm(labs[i] - labs[j]) for i in range(len(labs)) for j in range(i + 1, len(labs))))

def sym_lab_dist(labs_a, labs_b):
    d = np.linalg.norm(labs_a[:, None, :] - labs_b[None, :, :], axis=-1)
    return float(0.5 * (d.min(axis=1).mean() + d.min(axis=0).mean()))

# ---------------------------------------------------------------------------
# 10 Ecological Research Themes & Exact 100 Names
# ---------------------------------------------------------------------------
THEMES = [
    {
        "theme_id": "theme_01_forest_flux",
        "short": "forest_flux",
        "theme_zh": "森林碳通量与冠层生理",
        "theme_en": "Forest Carbon Flux & Canopy Physiology",
        "layout": "A",
        "hue_ranges": [(155, 255)],
        "names": ["松烟青峦", "杉影岚光", "苔痕暮霭", "寒柯凝翠", "空山新雨",
                  "幽篁月影", "层林秋霁", "枫冷松青", "翠微云深", "栖霞林雾"],
    },
    {
        "theme_id": "theme_02_soil_microbiome",
        "short": "soil_microbiome",
        "theme_zh": "土壤生物地球化学与微生物组",
        "theme_en": "Soil Biogeochemistry & Microbiome",
        "layout": "B",
        "hue_ranges": [(25, 95), (230, 310)],
        "names": ["远山苔原", "壤脉沉金", "褐土春霖", "岩骨苔衣", "腐殖暗香",
                  "赭石清泉", "砂砾微光", "泥销残雪", "矿脉青灰", "沃野秋壤"],
    },
    {
        "theme_id": "theme_03_wetland_ghg",
        "short": "wetland_ghg",
        "theme_zh": "湿地水文与温室气体通量",
        "theme_en": "Wetland Hydrology & GHG Fluxes",
        "layout": "A",
        "hue_ranges": [(165, 245)],
        "names": ["蒹葭苍露", "汀洲白沙", "芦雪寒江", "红树潮生", "泥炭暮云",
                  "鸥波烟浦", "菰蒲秋水", "泽国微澜", "汐落青滩", "寒塘鹤影"],
    },
    {
        "theme_id": "theme_04_urban_cooling",
        "short": "urban_cooling",
        "theme_zh": "城市森林降温与空气质量效应",
        "theme_en": "Urban Forest Cooling & Air Quality",
        "layout": "B",
        "hue_ranges": [(175, 265)],
        "names": ["晴荫街树", "碧瓦凉风", "城林暮色", "绿廊消夏", "霜枫涧石",
                  "檐影青梧", "霁雾清尘", "露台松风", "街角苔痕", "晚晴林荫"],
    },
    {
        "theme_id": "theme_05_agro_nitrogen",
        "short": "agro_nitrogen",
        "theme_zh": "农田氮循环与氨挥发减排",
        "theme_en": "Agroecosystem N Cycling & NH3 Mitigation",
        "layout": "A",
        "hue_ranges": [(45, 145), (210, 270)],
        "names": ["麦浪晴空", "稻香秋垄", "垄亩春烟", "黍禾清露", "桑田暮雨",
                  "青苗浅水", "谷雨新晴", "秸影寒霜", "渠水澄碧", "丰年琥珀"],
    },
    {
        "theme_id": "theme_06_remote_sensing_sif",
        "short": "remote_sensing_sif",
        "theme_zh": "植被遥感、叶绿素荧光与物候",
        "theme_en": "Remote Sensing, SIF & Phenology",
        "layout": "B",
        "hue_ranges": [(195, 325)],
        "names": ["星轨青穹", "荧光暮紫", "红边秋色", "晴空冠影", "云隙晨晖",
                  "极光苔影", "凌霄光谱", "霜叶返照", "苍穹物候", "晓雾林冠"],
    },
    {
        "theme_id": "theme_07_biodiversity_traits",
        "short": "biodiversity_traits",
        "theme_zh": "生物多样性、群落构建与功能性状",
        "theme_en": "Biodiversity, Assembly & Leaf Traits",
        "layout": "A",
        "hue_ranges": [(135, 315)],
        "names": ["晴川杏雨", "芳甸兰芷", "乔木春深", "藤萝暮紫", "溪山花影",
                  "高山杜鹃", "蕨影幽谷", "栎林秋实", "草木清晖", "群芳敛翠"],
    },
    {
        "theme_id": "theme_08_aquatic_plankton",
        "short": "aquatic_plankton",
        "theme_zh": "海洋与淡水浮游生态及营养盐循环",
        "theme_en": "Marine & Freshwater Plankton Ecology",
        "layout": "B",
        "hue_ranges": [(185, 265)],
        "names": ["沧海微澜", "浅湾硅藻", "碧海潮音", "珊瑚暮影", "寒流涌翠",
                  "澄湖秋月", "蓝湾晨雾", "月白汐蓝", "渊海幽光", "渔舟唱晚"],
    },
    {
        "theme_id": "theme_09_dryland_ecohydrology",
        "short": "dryland_ecohydrology",
        "theme_zh": "干旱草地、荒漠恢复与水碳耦合",
        "theme_en": "Dryland Restoration & Ecohydrology",
        "layout": "A",
        "hue_ranges": [(35, 125), (195, 255)],
        "names": ["敕勒苍茫", "沙洲胡杨", "戈壁晨霜", "荒原结皮", "瀚海绿洲",
                  "砾漠斜阳", "驼铃暮沙", "草甸秋风", "柠条烟雨", "陇原晴雪"],
    },
    {
        "theme_id": "theme_10_global_change_meta",
        "short": "global_change_meta",
        "theme_zh": "全球变化控制实验与多因子荟萃合成",
        "theme_en": "Global Change Experiments & Meta-Analysis",
        "layout": "B",
        "hue_ranges": [(180, 320)],
        "names": ["冰川暖流", "寒原春早", "碳汇风云", "旱涝同源", "苔原暖雪",
                  "季风变奏", "苍山冷暖", "紫苏秋梨", "极地暮晖", "万象归真"],
    },
]

# 6 preserved user-approved schemes (keyed by 1-based palette ID)
PRESERVED = {
    1: {
        "chord_type": "5色分类",
        "series": ["#3B5B7E", "#6E9F8E", "#97BED1", "#DEC08A", "#B56963"],
        "roles": ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5"],
        "extras": [],
        "cmap_stops": ["#3B5B7E", "#6E9F8E", "#97BED1", "#F4EFE6", "#DEC08A", "#B56963"],
    },
    11: {
        "chord_type": "6色分类",
        "series": ["#2F5C66", "#67927A", "#9BB8A8", "#D8C28A", "#C28A63", "#7E6B8F"],
        "roles": ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5", "分组 6"],
        "extras": [],
        "cmap_stops": ["#2F5C66", "#67927A", "#9BB8A8", "#F4F2EA", "#D8C28A", "#C28A63", "#7E6B8F"],
    },
    35: {
        "chord_type": "6色发散",
        "series": ["#3B6289", "#739EC2", "#A8C6CE", "#E5C79B", "#D4936A", "#A95C68"],
        "roles": ["冷端主线", "冷色中调", "冷色浅调", "暖色浅调", "暖色中调", "暖端主线"],
        "extras": [],
        "cmap_stops": ["#3B6289", "#739EC2", "#A8C6CE", "#F7F6F2", "#E5C79B", "#D4936A", "#A95C68"],
    },
    61: {
        "chord_type": "5色分类",
        "series": ["#4E5B88", "#7BA3B8", "#99C7B7", "#E3B982", "#B57292"],
        "roles": ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5"],
        "extras": [],
        "cmap_stops": ["#4E5B88", "#7BA3B8", "#99C7B7", "#F6F3EE", "#E3B982", "#B57292"],
    },
    78: {
        "chord_type": "8色全用途",
        "series": ["#3D5A80", "#779BBF", "#7BC0B5", "#E0B280", "#B66F8A"],
        "roles": ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5"],
        "extras": [("#C9D9E8", "冷色填充"), ("#E8D7DF", "暖色填充"), ("#F5F7FA", "热图零点")],
        "cmap_stops": ["#3D5A80", "#779BBF", "#C9D9E8", "#F5F7FA", "#E8D7DF", "#B66F8A"],
    },
    98: {
        "chord_type": "8色全用途",
        "series": ["#5B527A", "#8C82AD", "#73A2A7", "#CCA872", "#BF7A7A"],
        "roles": ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5"],
        "extras": [("#D6D2E5", "紫调填充"), ("#CFE2E3", "青调填充"), ("#F8F7FB", "热图零点")],
        "cmap_stops": ["#5B527A", "#8C82AD", "#D6D2E5", "#F8F7FB", "#EFE0C9", "#BF7A7A"],
    },
}

def build_swatch_entry(hx, role):
    lab = srgb_to_lab(hex_to_srgb(hx))
    L, C, h = lab_to_lch(lab)
    return {
        "hex": hx.upper(),
        "rgb": hex_to_rgb255(hx),
        "L_star": round(L, 1),
        "C_star": round(C, 1),
        "hue_deg": round(h, 1),
        "hsv_sat": round(hsv_sat(hx), 3),
        "wcag_white": round(wcag_white(hx), 2),
        "role": role,
    }

def sample_hue_from_ranges(rng, ranges):
    lo, hi = ranges[int(rng.integers(0, len(ranges)))]
    return float(rng.uniform(lo, hi))

def solve_palette(rng, theme, local_idx, accepted_labs):
    if local_idx in (0, 1, 2, 3):
        chord_type = "5色分类"
        k = 5
        mode = "duet" if local_idx % 2 == 0 else "analogous"
        roles = ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5"]
    elif local_idx in (4, 5):
        chord_type = "6色发散"
        k = 6
        mode = "diverging"
        roles = ["冷端主线", "冷色中调", "冷色浅调", "暖色浅调", "暖色中调", "暖端主线"]
    elif local_idx == 6:
        chord_type = "6色分类"
        k = 6
        mode = "cat6"
        roles = ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5", "分组 6"]
    else:
        chord_type = "8色全用途"
        k = 5
        mode = "wheel8"
        roles = ["深色主线", "分组 2", "分组 3", "分组 4", "分组 5"]

    for attempt in range(18000):
        # Gradually widen hue bias only if crowded after 6000 attempts
        if attempt < 6000:
            h_anchor = sample_hue_from_ranges(rng, theme["hue_ranges"])
        else:
            h_anchor = float(rng.uniform(0.0, 360.0))

        # Keep primary anchor mostly cool/deep slate/pine/plum/ochre-brown for good print readability
        if mode == "diverging":
            if attempt < 6000:
                h_cool = float(rng.uniform(185.0, 290.0))
            else:
                h_cool = float(rng.uniform(175.0, 305.0))
            h_warm = (h_cool + float(rng.uniform(145.0, 215.0))) % 360.0
            hues = [
                h_cool,
                h_cool + float(rng.uniform(-20.0, 20.0)),
                h_cool + float(rng.uniform(-28.0, 28.0)),
                h_warm + float(rng.uniform(-28.0, 28.0)),
                h_warm + float(rng.uniform(-20.0, 20.0)),
                h_warm,
            ]
            Ls = [
                float(rng.uniform(35.5, 41.5)),
                float(rng.uniform(58.0, 64.0)),
                float(rng.uniform(74.5, 79.5)),
                float(rng.uniform(76.5, 81.2)),
                float(rng.uniform(61.5, 67.5)),
                float(rng.uniform(45.5, 51.5)),
            ]
            Cs = rng.uniform(15.0, 31.0, k)
            Cs[2] = float(rng.uniform(11.0, 19.5))
            Cs[3] = float(rng.uniform(12.5, 22.0))
        elif mode == "duet":
            offs = [0.0, float(rng.uniform(-55, -26)), float(rng.uniform(26, 58)),
                    float(rng.uniform(135, 178)), float(rng.uniform(188, 228))]
            hues = [(h_anchor + o) % 360.0 for o in offs]
            L_pool = rng.permutation([54.0, 63.0, 72.0, 78.0])
            Ls = np.concatenate([[float(rng.uniform(35.5, 41.8))], L_pool + rng.uniform(-2.0, 2.0, 4)])
            Cs = rng.uniform(14.5, 31.5, k)
        elif mode == "analogous":
            offs = [0.0, float(rng.uniform(28, 50)), float(rng.uniform(62, 92)),
                    float(rng.uniform(150, 188)), float(rng.uniform(202, 242))]
            hues = [(h_anchor + o) % 360.0 for o in offs]
            L_pool = rng.permutation([53.5, 63.0, 72.5, 78.0])
            Ls = np.concatenate([[float(rng.uniform(35.5, 41.8))], L_pool + rng.uniform(-2.0, 2.0, 4)])
            Cs = rng.uniform(14.5, 31.5, k)
        elif mode == "cat6":
            offs = np.linspace(0.0, 360.0, 6, endpoint=False) + rng.uniform(-20.0, 20.0, 6)
            hues = [(h_anchor + o) % 360.0 for o in offs]
            L_pool = rng.permutation([49.5, 58.0, 66.0, 73.0, 79.5])
            Ls = np.concatenate([[float(rng.uniform(35.0, 41.5))], L_pool + rng.uniform(-1.8, 1.8, 5)])
            Cs = rng.uniform(15.0, 31.0, k)
        else:  # wheel8
            offs = np.linspace(0.0, 360.0, 5, endpoint=False) + rng.uniform(-24.0, 24.0, 5)
            hues = [(h_anchor + o) % 360.0 for o in offs]
            L_pool = rng.permutation([54.0, 63.0, 71.5, 78.0])
            Ls = np.concatenate([[float(rng.uniform(35.5, 41.8))], L_pool + rng.uniform(-2.0, 2.0, 4)])
            Cs = rng.uniform(15.0, 31.5, k)

        # Keep chroma in strict low-saturation band
        Cs[0] = float(np.clip(Cs[0], 15.0, 28.5))
        cols = [lch_to_hex(Ls[i], Cs[i], hues[i], max_sat=0.54) for i in range(k)]
        if any(c is None for c in cols):
            continue
        if wcag_white(cols[0]) < 5.8:
            continue
        # Ensure all active colors have chroma <= 33.5 and L* <= 82.0
        labs = np.array([srgb_to_lab(hex_to_srgb(c)) for c in cols])
        lchs = [lab_to_lch(lb) for lb in labs]
        if any(L > 82.0 or C > 33.5 for L, C, _ in lchs):
            continue
        if min_de(cols) < 16.5:
            continue
        if min_de(cols, M_DEUT) < 11.8:
            continue
        if min_de(cols, M_PROT) < 11.8:
            continue

        # Cross-palette uniqueness check (relax slightly only as absolute safety net after 12000 tries)
        min_sym = 8.0 if attempt < 12000 else 7.2
        if any(sym_lab_dist(labs, prev) < min_sym for prev in accepted_labs):
            continue

        extras = []
        if chord_type == "8色全用途":
            h_cool = lchs[0][2]
            h_warm = lchs[-1][2]
            fc = lch_to_hex(86.2, 9.5, h_cool, max_sat=0.54, allow_soft_tint=True)
            fw = lch_to_hex(87.2, 9.5, h_warm, max_sat=0.54, allow_soft_tint=True)
            zr = lch_to_hex(97.2, 2.0, h_cool, max_sat=0.54, allow_soft_tint=True)
            extras = [(fc, "冷色填充"), (fw, "暖色填充"), (zr, "热图零点")]
            cmap_stops = [cols[0], cols[1], fc, zr, fw, cols[4]]
        elif chord_type == "6色发散":
            cmap_stops = [cols[0], cols[1], cols[2], "#F7F6F2", cols[3], cols[4], cols[5]]
        elif chord_type == "6色分类":
            cmap_stops = [cols[0], cols[1], cols[2], "#F4F2EA", cols[3], cols[4], cols[5]]
        else:
            cmap_stops = [cols[0], cols[1], cols[2], "#F5F3ED", cols[3], cols[4]]

        return {
            "chord_type": chord_type,
            "series": cols,
            "roles": roles,
            "extras": extras,
            "cmap_stops": cmap_stops,
            "labs": labs,
        }

    raise RuntimeError(f"Failed to solve palette for {theme['theme_id']} slot {local_idx}")

def write_python_loader():
    code = '''"""Loader for 100 low-saturation, colorblind-verified ecological scientific palettes."""

from __future__ import annotations

import json
import os
from typing import Any

from matplotlib.colors import LinearSegmentedColormap

_JSON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "palettes_100.json")

with open(_JSON_PATH, "r", encoding="utf-8") as _f:
    _DATA: list[dict[str, Any]] = json.load(_f)

_BY_ID = {item["id"]: item for item in _DATA}
_BY_CODE = {item["code"]: item for item in _DATA}
_BY_NAME = {item["zh_name"]: item for item in _DATA}
_BY_SLUG = {item["slug"]: item for item in _DATA}


def list_palettes(theme_id: str | None = None) -> list[dict[str, Any]]:
    """Return all palette metadata dicts, optionally filtered by theme_id."""
    if theme_id is None:
        return list(_DATA)
    return [p for p in _DATA if p["theme_id"] == theme_id]


def get_meta(key: int | str) -> dict[str, Any]:
    """Look up palette metadata by integer ID (1..100), code ('001'), Chinese name, or slug."""
    if isinstance(key, int) and key in _BY_ID:
        return _BY_ID[key]
    s = str(key).strip()
    if s in _BY_CODE:
        return _BY_CODE[s]
    if s.isdigit() and int(s) in _BY_ID:
        return _BY_ID[int(s)]
    if s in _BY_NAME:
        return _BY_NAME[s]
    if s in _BY_SLUG:
        return _BY_SLUG[s]
    raise KeyError(f"Palette not found: {key!r}")


def get_palette(key: int | str, include_extras: bool = False) -> list[str]:
    """Return HEX color list. Active series colors are returned by default."""
    meta = get_meta(key)
    if include_extras:
        return [sw["hex"] for sw in meta["swatches"]]
    return list(meta["series"])


def get_cmap(key: int | str, name: str | None = None, n_colors: int = 256) -> LinearSegmentedColormap:
    """Return a Matplotlib LinearSegmentedColormap built from the palette stops."""
    meta = get_meta(key)
    return LinearSegmentedColormap.from_list(name or meta["slug"], meta["cmap_stops"], N=n_colors)
'''
    with open(os.path.join(PAL_DIR, "ecology_palettes.py"), "w", encoding="utf-8") as f:
        f.write(code)

def write_r_loader(palettes):
    lines = [
        "# Self-contained loader for 100 low-saturation, colorblind-verified ecological palettes",
        "# Usage:",
        '#   source("palettes/ecology_palettes.R")',
        '#   get_eco_palette("001")',
        '#   ggplot(...) + scale_color_eco("松烟青峦")',
        '#   ggplot(...) + scale_fill_eco("078", discrete = FALSE)',
        "",
        "eco_palettes <- list(",
    ]
    for idx, p in enumerate(palettes):
        cols = ", ".join(f'"{h}"' for h in p["series"])
        comma = "," if idx < len(palettes) - 1 else ""
        lines.append(f'  `{p["code"]}` = c({cols}){comma} # {p["zh_name"]} ({p["theme_zh"]})')
    lines.append(")")
    lines.append("")
    lines.append("eco_cmaps <- list(")
    for idx, p in enumerate(palettes):
        cols = ", ".join(f'"{h}"' for h in p["cmap_stops"])
        comma = "," if idx < len(palettes) - 1 else ""
        lines.append(f'  `{p["code"]}` = c({cols}){comma}')
    lines.append(")")
    lines.append("")
    lines.append("eco_name_to_code <- c(")
    for idx, p in enumerate(palettes):
        comma = "," if idx < len(palettes) - 1 else ""
        lines.append(f'  "{p["zh_name"]}" = "{p["code"]}"{comma}')
    lines.append(")")
    lines.append("")
    lines.append("eco_slug_to_code <- c(")
    for idx, p in enumerate(palettes):
        comma = "," if idx < len(palettes) - 1 else ""
        lines.append(f'  "{p["slug"]}" = "{p["code"]}"{comma}')
    lines.append(")")
    lines.append("")
    helper = '''resolve_eco_code <- function(key) {
  k <- as.character(key)
  if (grepl("^[0-9]+$", k)) {
    k <- sprintf("%03d", as.integer(k))
  }
  if (k %in% names(eco_palettes)) return(k)
  if (k %in% names(eco_name_to_code)) return(unname(eco_name_to_code[k]))
  if (k %in% names(eco_slug_to_code)) return(unname(eco_slug_to_code[k]))
  stop(sprintf("Palette not found: %s", k), call. = FALSE)
}

get_eco_palette <- function(key, n = NULL) {
  code <- resolve_eco_code(key)
  pal <- unname(eco_palettes[[code]])
  if (is.null(n)) return(pal)
  if (n <= length(pal)) return(pal[seq_len(n)])
  grDevices::colorRampPalette(pal)(n)
}

get_eco_cmap <- function(key, n = 256) {
  code <- resolve_eco_code(key)
  stops <- unname(eco_cmaps[[code]])
  grDevices::colorRampPalette(stops)(n)
}

scale_color_eco <- function(key, discrete = TRUE, ...) {
  if (!requireNamespace("ggplot2", quietly = TRUE)) {
    stop("Package ggplot2 is required for scale_color_eco().", call. = FALSE)
  }
  if (discrete) {
    ggplot2::scale_color_manual(values = get_eco_palette(key), ...)
  } else {
    ggplot2::scale_color_gradientn(colours = get_eco_cmap(key), ...)
  }
}

scale_fill_eco <- function(key, discrete = TRUE, ...) {
  if (!requireNamespace("ggplot2", quietly = TRUE)) {
    stop("Package ggplot2 is required for scale_fill_eco().", call. = FALSE)
  }
  if (discrete) {
    ggplot2::scale_fill_manual(values = get_eco_palette(key), ...)
  } else {
    ggplot2::scale_fill_gradientn(colours = get_eco_cmap(key), ...)
  }
}
'''
    lines.append(helper)
    with open(os.path.join(PAL_DIR, "ecology_palettes.R"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    rng = np.random.default_rng(20261225)
    # Pre-load the 6 preserved palettes into uniqueness tracker first
    accepted_labs = []
    for pid in sorted(PRESERVED.keys()):
        labs = np.array([srgb_to_lab(hex_to_srgb(h)) for h in PRESERVED[pid]["series"]])
        accepted_labs.append(labs)

    palettes = []
    pid = 0
    for theme in THEMES:
        for local_idx, zh_name in enumerate(theme["names"]):
            pid += 1
            code = f"{pid:03d}"
            slug = f"{code}_{theme['short']}_{local_idx+1:02d}"
            card_rel = f"cards/{theme['theme_id']}/{slug}.png"

            if pid in PRESERVED:
                spec = PRESERVED[pid]
                series = spec["series"]
                roles = spec["roles"]
                extras = spec["extras"]
                cmap_stops = spec["cmap_stops"]
                chord_type = spec["chord_type"]
            else:
                spec = solve_palette(rng, theme, local_idx, accepted_labs)
                series = spec["series"]
                roles = spec["roles"]
                extras = spec["extras"]
                cmap_stops = spec["cmap_stops"]
                chord_type = spec["chord_type"]
                accepted_labs.append(spec["labs"])

            swatches = [build_swatch_entry(hx, rl) for hx, rl in zip(series, roles)]
            for hx, rl in extras:
                swatches.append(build_swatch_entry(hx, rl))

            entry = {
                "id": pid,
                "code": code,
                "zh_name": zh_name,
                "slug": slug,
                "theme_id": theme["theme_id"],
                "theme_short": theme["short"],
                "theme_zh": theme["theme_zh"],
                "theme_en": theme["theme_en"],
                "layout": theme["layout"],
                "chord_type": chord_type,
                "card_path": card_rel,
                "series": series,
                "extras": [{"hex": hx, "role": rl} for hx, rl in extras],
                "cmap_stops": cmap_stops,
                "swatches": swatches,
                "min_de_normal": round(min_de(series), 1),
                "min_de_deutan": round(min_de(series, M_DEUT), 1),
                "min_de_protan": round(min_de(series, M_PROT), 1),
                "primary_wcag_white": round(wcag_white(series[0]), 2),
                "max_hsv_sat": round(max(hsv_sat(s["hex"]) for s in swatches), 3),
                "preserved_seed": pid in PRESERVED,
            }
            palettes.append(entry)

    # Write JSON
    json_path = os.path.join(PAL_DIR, "palettes_100.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(palettes, f, ensure_ascii=False, indent=2)

    # Write flat CSV (one row per swatch)
    csv_path = os.path.join(PAL_DIR, "palettes_100.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "id", "code", "zh_name", "slug", "theme_id", "theme_zh", "chord_type",
            "swatch_index", "hex", "r", "g", "b", "L_star", "C_star", "hue_deg",
            "hsv_sat", "wcag_white", "role",
            "min_de_normal", "min_de_deutan", "min_de_protan", "card_path"
        ])
        for p in palettes:
            for idx, sw in enumerate(p["swatches"], start=1):
                w.writerow([
                    p["id"], p["code"], p["zh_name"], p["slug"], p["theme_id"], p["theme_zh"],
                    p["chord_type"], idx, sw["hex"], sw["rgb"][0], sw["rgb"][1], sw["rgb"][2],
                    sw["L_star"], sw["C_star"], sw["hue_deg"], sw["hsv_sat"], sw["wcag_white"],
                    sw["role"], p["min_de_normal"], p["min_de_deutan"], p["min_de_protan"],
                    p["card_path"]
                ])

    write_python_loader()
    write_r_loader(palettes)

    # Print summary stats
    de_n = [p["min_de_normal"] for p in palettes]
    de_d = [p["min_de_deutan"] for p in palettes]
    de_p = [p["min_de_protan"] for p in palettes]
    sats = [p["max_hsv_sat"] for p in palettes]
    wcs = [p["primary_wcag_white"] for p in palettes]
    print(f"Generated {len(palettes)} palettes ({sum(len(p['swatches']) for p in palettes)} total swatches).")
    print(f"min_de_normal: min={min(de_n):.1f}, median={np.median(de_n):.1f}")
    print(f"min_de_deutan: min={min(de_d):.1f}, median={np.median(de_d):.1f}")
    print(f"min_de_protan: min={min(de_p):.1f}, median={np.median(de_p):.1f}")
    print(f"primary_wcag_white: min={min(wcs):.2f}, median={np.median(wcs):.2f}")
    print(f"max_hsv_sat across ALL swatches: {max(sats):.3f}")
    # Check pairwise cross-palette min symmetric distance
    all_labs = [np.array([srgb_to_lab(hex_to_srgb(h)) for h in p["series"]]) for p in palettes]
    min_sym = 999.0
    min_pair = None
    for i in range(len(all_labs)):
        for j in range(i + 1, len(all_labs)):
            d = sym_lab_dist(all_labs[i], all_labs[j])
            if d < min_sym:
                min_sym = d
                min_pair = (palettes[i]["code"], palettes[j]["code"])
    print(f"cross-palette min symmetric Lab distance: {min_sym:.2f} (pair {min_pair})")

if __name__ == "__main__":
    main()
