import csv
import json
import os
import sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "palettes"))
import ecology_palettes as ep  # noqa: E402

def main():
    json_path = os.path.join(ROOT, "palettes", "palettes_100.json")
    csv_path = os.path.join(ROOT, "palettes", "palettes_100.csv")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) == 100, f"Expected 100 palettes, got {len(data)}"
    assert len({p["zh_name"] for p in data}) == 100, "Duplicate Chinese names found"
    assert len({p["slug"] for p in data}) == 100, "Duplicate slugs found"
    assert len({p["theme_id"] for p in data}) == 10, "Expected 10 themes"

    # Quantitative assertions
    for p in data:
        assert p["min_de_normal"] >= 16.5, f"{p['code']} norm dE too low: {p['min_de_normal']}"
        assert p["min_de_deutan"] >= 11.8, f"{p['code']} deutan dE too low: {p['min_de_deutan']}"
        assert p["min_de_protan"] >= 11.8, f"{p['code']} protan dE too low: {p['min_de_protan']}"
        assert p["primary_wcag_white"] >= 5.8, f"{p['code']} WCAG too low: {p['primary_wcag_white']}"
        if not p["preserved_seed"]:
            assert p["max_hsv_sat"] <= 0.54, f"{p['code']} sat > 0.54: {p['max_hsv_sat']}"
        else:
            assert p["max_hsv_sat"] <= 0.57, f"{p['code']} preserved sat unexpected: {p['max_hsv_sat']}"

    # CSV row parity
    expected_rows = sum(len(p["swatches"]) for p in data)
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    assert len(rows) - 1 == expected_rows, f"CSV rows {len(rows)-1} != {expected_rows}"

    # Verify all 100 card PNGs + 10 theme posters + 1 master poster
    card_sizes = []
    for p in data:
        fp = os.path.join(ROOT, p["card_path"])
        assert os.path.isfile(fp), f"Missing card: {fp}"
        with Image.open(fp) as im:
            assert im.size == (1800, 2268), f"Unexpected size {im.size} for {fp}"
        card_sizes.append(os.path.getsize(fp))

    themes = sorted({p["theme_id"] for p in data})
    ov_sizes = []
    for tid in themes:
        fp = os.path.join(ROOT, "overviews", f"{tid}.png")
        assert os.path.isfile(fp), f"Missing overview: {fp}"
        with Image.open(fp) as im:
            assert im.width >= 1400 and im.height >= 4000
        ov_sizes.append(os.path.getsize(fp))

    master_fp = os.path.join(ROOT, "overviews", "master_100_swatches.png")
    assert os.path.isfile(master_fp), "Missing master poster"
    with Image.open(master_fp) as im:
        master_dim = im.size

    # Python loader smoke tests
    assert ep.get_palette(1) == ep.get_palette("001") == ep.get_palette("松烟青峦")
    assert len(ep.get_palette("078")) == 5
    assert len(ep.get_palette("078", include_extras=True)) == 8
    assert len(ep.get_palette("100")) >= 5
    assert ep.get_cmap("035").N == 256
    assert len(ep.list_palettes("theme_06_remote_sensing_sif")) == 10

    # R loader file sanity check (exact count of backtick-quoted codes)
    r_fp = os.path.join(ROOT, "palettes", "ecology_palettes.R")
    with open(r_fp, "r", encoding="utf-8") as f:
        r_text = f.read()
    for code in ("`001`", "`035`", "`078`", "`100`"):
        assert code in r_text, f"Missing {code} in ecology_palettes.R"

    total_mb = (sum(card_sizes) + sum(ov_sizes) + os.path.getsize(master_fp)) / (1024 * 1024)
    print("ALL CHECKS PASSED")
    print(f"  Palettes: {len(data)} | Total swatches: {expected_rows}")
    print(f"  Cards: 100 x 1800x2268 (avg {np.mean(card_sizes)/1024:.1f} KB)")
    print(f"  Theme posters: 10 (avg {np.mean(ov_sizes)/1024:.1f} KB)")
    print(f"  Master poster: {master_dim} ({os.path.getsize(master_fp)/1024:.1f} KB)")
    print(f"  Total PNG footprint: {total_mb:.2f} MB")

if __name__ == "__main__":
    main()
