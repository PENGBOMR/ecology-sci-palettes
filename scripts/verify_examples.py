import ast
import collections
import json
import os
import subprocess
import sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX_DIR = os.path.join(ROOT, "examples")
CAT_PATH = os.path.join(EX_DIR, "examples_catalog.json")

def main():
    with open(CAT_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)

    assert len(entries) == 100, f"Expected 100 examples, got {len(entries)}"
    assert len({e["study_zh"] for e in entries}) == 100, "Duplicate study_zh found"
    assert len({e["study_en"] for e in entries}) == 100, "Duplicate study_en found"
    assert len({e["script_name"] for e in entries}) == 100, "Duplicate script_name found"

    # Exact 25 archetypes x 4 distribution
    arch_counts = collections.Counter(e["arch_id"] for e in entries)
    assert len(arch_counts) == 25 and all(v == 4 for v in arch_counts.values()), f"Bad arch counts: {arch_counts}"

    # All 10 examples within every theme must use 10 distinct archetypes
    by_theme = collections.defaultdict(list)
    for e in entries:
        by_theme[e["theme_id"]].append(e)
    assert len(by_theme) == 10
    for tid, items in by_theme.items():
        assert len(items) == 10
        assert len({x["arch_id"] for x in items}) == 10, f"Theme {tid} has repeated archetype"

    # AST parse all 100 standalone scripts & check all 100 figure PNGs
    fig_sizes = []
    for e in entries:
        sp = os.path.join(EX_DIR, "scripts", e["script_name"])
        assert os.path.isfile(sp), f"Missing script: {sp}"
        with open(sp, "r", encoding="utf-8") as f:
            ast.parse(f.read(), filename=sp)
        fp = os.path.join(ROOT, e["fig_rel"])
        assert os.path.isfile(fp), f"Missing figure: {fp}"
        with Image.open(fp) as im:
            assert im.size == (1914, 825), f"Unexpected size {im.size} for {fp}"
        fig_sizes.append(os.path.getsize(fp))

    # Check 10 theme overviews + master 5x5 poster
    ov_sizes = []
    for tid in sorted(by_theme.keys()):
        fp = os.path.join(EX_DIR, "overviews", f"ex_{tid}.png")
        assert os.path.isfile(fp), f"Missing theme overview: {fp}"
        with Image.open(fp) as im:
            assert im.width >= 1500 and im.height >= 1500
        ov_sizes.append(os.path.getsize(fp))

    master_fp = os.path.join(EX_DIR, "overviews", "examples_master_25_archetypes.png")
    assert os.path.isfile(master_fp), "Missing master 25-archetype poster"
    with Image.open(master_fp) as im:
        master_dim = im.size
    ov_sizes.append(os.path.getsize(master_fp))

    # Cold-start subprocess check on 5 diverse scripts (different cwd to prove path independence)
    sample_codes = {"001", "015", "035", "064", "091"}
    sampled = [e for e in entries if e["code"] in sample_codes]
    for e in sampled:
        sp = os.path.join(EX_DIR, "scripts", e["script_name"])
        res = subprocess.run([sys.executable, sp], cwd=os.path.dirname(ROOT),
                             capture_output=True, text=True)
        assert res.returncode == 0, f"Cold run failed for {sp}: {res.stderr}"

    total_mb = (sum(fig_sizes) + sum(ov_sizes)) / (1024 * 1024)
    print("ALL EXAMPLE CHECKS PASSED")
    print(f"  Studies: 100 unique zh & en titles | Archetypes: 25 x 4 (10 distinct per theme)")
    print(f"  Scripts: 100 AST-clean | Cold-run tested: {sorted(sample_codes)}")
    print(f"  Figures: 100 x 1914x825 (avg {np.mean(fig_sizes)/1024:.1f} KB, sum {sum(fig_sizes)/1024/1024:.2f} MB)")
    print(f"  Overviews: 10 theme posters + master {master_dim} ({sum(ov_sizes)/1024/1024:.2f} MB)")
    print(f"  Total examples PNG footprint: {total_mb:.2f} MB")

if __name__ == "__main__":
    main()
