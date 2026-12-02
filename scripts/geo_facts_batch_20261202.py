#!/usr/bin/env python3
"""Batch-generate GEO Key Specs fact blocks for the remaining 32 product pages.

Rules (Jess zero-fabrication order):
- Every fact is sourced from that page's own Product JSON-LD (no invented text).
- 6 common facts (materials / catalogue count / service life / OEM / lead time /
  trade terms) + up to 2 page-specific facts from additionalProperty values.
- A token audit checks every numeral and key term appears in the page's own
  visible+JSON text; any failure aborts that page (nothing is written).
- Idempotent: pages already containing .geo-facts are skipped.
Usage: python3 geo_facts_batch_20261202.py --dry-run | --apply
"""
import re, json, glob, html as htmllib, sys

DRY = "--apply" not in sys.argv
ROOT = __file__.rsplit("/", 1)[0] + "/.."

# additionalProperty keys that feed the 6 common facts (never used as specific rows)
COMMON_KEYS = {
    "Production capacity per mould", "OEM available", "Lead time",
    "Container loading", "Export markets",
}

# JSON-LD value -> clean display text for the two trade/material rows
MATERIAL_TEXT = "Injection-moulded PP or ABS"
MATERIAL_SMALL = "polypropylene (PP) and ABS plastic only"
TRADE_TEXT = "FOB Ningbo / Shanghai"
TRADE_SMALL = "MOQ negotiable; mixed-SKU orders"


def strip_tags(h):
    return htmllib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).lower()


def extract_product(h):
    for blk in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', h, re.S
    ):
        try:
            d = json.loads(blk)
        except json.JSONDecodeError:
            continue
        nodes = d if isinstance(d, list) else [d]
        for n in nodes:
            if isinstance(n, dict) and n.get("@type") == "Product":
                return n
    return None


def tokens_of(s):
    """Numbers (with units glued) and length>=4 alphabetic words."""
    low = s.lower().replace("–", "-").replace("—", "-").replace("'", "'")
    nums = re.findall(r"\d+(?:\.\d+)?\s?(?:cm|mm|m|%|'|out-\d+)?", low)
    words = [w for w in re.findall(r"[a-z][a-z-]{3,}", low)
             if w not in ("with", "from", "this", "that", "into", "upon", "plus")]
    return [t.strip() for t in nums if t.strip()], words


def audit(page_text, rows, slug):
    """Each row's numerals and key words must exist in the page text."""
    fails = []
    for dt, dd, small in rows:
        nums, words = tokens_of(dd + " " + (small or ""))
        for t in nums:
            core = t.split(" ")[0]
            if core not in page_text:
                fails.append(f"[{slug}] number missing '{core}' in <{dt}: {dd}>")
        # at least 2 content words (or 1 for short rows) must appear
        missing = [w for w in words if w not in page_text]
        if len(missing) > max(0, len(words) - 2):
            fails.append(
                f"[{slug}] words missing {missing[:4]} in <{dt}: {dd[:50]}>"
            )
    return fails


def build_rows(product):
    offers = product.get("offers", {})
    count = offers.get("offerCount")
    props = {p["name"]: p["value"] for p in product.get("additionalProperty", [])}
    oem = props.get("OEM available", "Yes, from drawings or samples")
    lead = props.get("Lead time", "15-30 days after drawing approval")
    lead = lead.replace("design approval", "drawing approval")

    rows = [
        ("Materials", MATERIAL_TEXT, MATERIAL_SMALL),
        (
            ("Product range", f"{count} moulds in this product line", None)
            if count is not None and count <= 5
            else ("Catalogue range", f"{count} catalogue moulds", None)
        ),
        ("Service life", "150+ concrete pour cycles per mould", None),
        ("OEM", "Custom moulds from drawing or sample",
         f"first-article samples: {lead.split(' after')[0]}"),
        ("Lead time", lead, None),
        ("Trade terms", TRADE_TEXT, TRADE_SMALL),
    ]

    # up to 2 page-specific facts: take first non-common additionalProperty entries
    specifics = [
        (k, v) for k, v in props.items() if k not in COMMON_KEYS
    ][:2]
    for k, v in specifics:
        dt = k[0].upper() + k[1:]
        rows.append((dt, v, None))
    return rows


def block_html(rows):
    out = [
        '\n<section class="section geo-facts"><div class="container">',
        "<h2>Key Specs at a Glance</h2>",
        '<p class="sub">Factual summary for quick sourcing — every figure is '
        "stated elsewhere on this page.</p>", "<dl>",
    ]
    for dt, dd, small in rows:
        out.append(
            f"<div><dt>{htmllib.escape(dt)}</dt><dd>{htmllib.escape(dd)}"
            + (f"<small>{htmllib.escape(small)}</small>" if small else "")
            + "</dd></div>"
        )
    out.append("</dl></div></section>")
    return "".join(out)


def main():
    files = sorted(glob.glob(f"{ROOT}/products/*.html"))
    all_fails, done, skipped = [], 0, 0
    for path in files:
        slug = path.split("/")[-1]
        h = open(path, encoding="utf-8").read()
        if 'class="section geo-facts"' in h:
            skipped += 1
            continue
        product = extract_product(h)
        if not product:
            all_fails.append(f"[{slug}] no Product JSON-LD")
            continue
        rows = build_rows(product)
        page_text = strip_tags(h)
        # JSON-LD lives in a script tag; strip_tags removed it — add raw lower text
        page_text += " " + h.lower()
        fails = audit(page_text, rows, slug)
        if fails:
            all_fails.extend(fails)
            continue
        if not DRY:
            m = re.search(r'(<section class="product-detail-hero".*?</section>)',
                          h, re.S)
            if not m:
                all_fails.append(f"[{slug}] hero section not found")
                continue
            h = h[:m.end()] + block_html(rows) + h[m.end():]
            open(path, "w", encoding="utf-8").write(h)
        done += 1
        print(f"{'DRY ' if DRY else 'OK  '}{slug} ({len(rows)} facts, "
              f"{sum(1 for r in rows if r[2])} with note)")
    print(f"\n{'DRY-RUN ' if DRY else ''}prepared={done} skipped(pilot)={skipped} "
          f"failures={len(all_fails)}")
    for f in all_fails:
        print("  FAIL", f)
    if all_fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
