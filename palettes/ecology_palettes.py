"""Loader for 100 low-saturation, colorblind-verified ecological scientific palettes."""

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
