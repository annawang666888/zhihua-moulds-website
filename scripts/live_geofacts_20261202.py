#!/usr/bin/env python3
"""Verify all 35 product pages serve the .geo-facts block on production."""
import glob, subprocess, concurrent.futures as cf

BASE = "https://zhihuamoulds.com/products/"
slugs = [p.split("/")[-1].replace(".html", "")
         for p in sorted(glob.glob("products/*.html"))]

def check(slug):
    url = BASE + slug
    r = subprocess.run(
        ["curl", "-sL", "-A", "Mozilla/5.0", "--max-time", "25", url],
        capture_output=True, text=True)
    n = r.stdout.count('class="section geo-facts"')
    dt = r.stdout.count("<dt>")
    return slug, n, dt

ok = bad = 0
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for slug, n, dt in ex.map(check, slugs):
        if n == 1 and dt >= 6:
            ok += 1
        else:
            bad += 1
            print(f"FAIL {slug}: block={n} dt={dt}")
print(f"LIVE geo-facts: {ok}/{len(slugs)} ok, {bad} fail")
