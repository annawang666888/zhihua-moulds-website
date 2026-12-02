#!/usr/bin/env python3
"""Insert GEO Key Specs fact blocks into 3 pilot product pages (idempotent).
Block goes directly after the product-detail-hero section. All figures come
from the approved demo HTML (sourced from each page's existing copy)."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = ROOT / "products"

# (filename, [(dt, dd_main, dd_small_or_None), ...])
PAGES = {
    "concrete-spacer-block-moulds.html": [
        ("Manufacturing process", "Injection moulding",
         "in-house steel tools, precision-machined cavities"),
        ("Materials", "Reinforced PP or ABS only",
         "injection-moulded polypropylene or ABS — no other mould materials offered"),
        ("Service life", "150+ concrete pour cycles per mould", None),
        ("Catalogue range", "72 qualified moulds across 11 categories",
         "triangular, sloped, conical, square, saddle, bar strip, plum-blossom, round disc, slot insert, ballast"),
        ("1-out-N cavities", "Up to 1-out-100 per pour",
         "examples: 1-out-25 / 36 / 42 / 100"),
        ("Cover thickness range", "5 mm to 100 mm rebar cover",
         "saddle 5–45 mm, plum-blossom up to 75–100 mm, round-disc cover up to 78.5 mm"),
        ("OEM", "Custom profiles from drawing or sample",
         "first-article samples in 15–30 days after approval"),
        ("MOQ &amp; shipping", "MOQ negotiable; mixed-SKU orders common",
         "FOB Ningbo / Shanghai"),
    ],
    "tree-ring-moulds.html": [
        ("Product type", "Tree rings, tree-pit surrounds, modular grates, planter edging", None),
        ("Diameter range", "40 cm to 150 cm tree pits", None),
        ("Catalogue range", "48 qualified moulds",
         "modular rings, straight / elbow / corner segments, planters"),
        ("Materials", "Injection-moulded PP or ABS only", None),
        ("Service life", "150+ concrete pour cycles per mould", None),
        ("OEM", "Custom pit diameter, segment length, height and motifs from drawings",
         "15–30 days to first-article samples"),
        ("MOQ &amp; packing", "MOQ negotiable; mixed-SKU packing support", None),
        ("Shipping", "FOB Ningbo / Shanghai, container loading planned per set size", None),
    ],
    "concrete-post-pile-moulds.html": [
        ("Catalogue range", "32 moulds across 4 groups",
         "cylindrical columns, imitation-wood piles, square posts, marker piles"),
        ("Length range", "41 cm bollards up to 2.9 m fence posts", None),
        ("Long-post construction", "Single-piece to 2.4 m; spliced / two-section above",
         "260×13.2×10.3 cm spliced, 250×25×25 cm two-section ABS"),
        ("Custom marking", "Embossed warning text &amp; logos engraved into mould",
         "railway cable markers, &ldquo;No Trespassing&rdquo; boundary posts"),
        ("Materials", "PP standard; ABS for large / complex sections", None),
        ("Service life", "150+ concrete pour cycles per mould", None),
        ("Concrete spec", "C25–C30 with vibration &amp; standard curing", None),
        ("MOQ &amp; lead time", "MOQ negotiable; made-to-order 15–30 days",
         "long posts load in 40'HQ, FOB Ningbo / Shanghai"),
    ],
}


def build_block(rows):
    parts = [
        '\n<section class="section geo-facts"><div class="container">',
        '<h2>Key Specs at a Glance</h2>',
        '<p class="sub">Factual summary for quick sourcing — every figure is stated elsewhere on this page.</p>',
        '<dl>',
    ]
    for dt, dd, small in rows:
        parts.append(f'<div><dt>{dt}</dt><dd>{dd}'
                     + (f'<small>{small}</small>' if small else '')
                     + '</dd></div>')
    parts.append('</dl></div></section>')
    return "".join(parts)


def main():
    for fname, rows in PAGES.items():
        p = PRODUCTS / fname
        html = p.read_text(encoding="utf-8")
        if 'class="section geo-facts"' in html:
            print(f"SKIP (already has geo-facts): {fname}")
            continue
        # end of the product-detail-hero section
        m = re.search(r'(<section class="product-detail-hero".*?</section>)',
                      html, re.S)
        if not m:
            print(f"ERROR: hero not found in {fname}")
            sys.exit(1)
        block = build_block(rows)
        html = html[:m.end()] + block + html[m.end():]
        p.write_text(html, encoding="utf-8")
        print(f"OK: {fname} (+{len(rows)} facts)")


if __name__ == "__main__":
    main()
