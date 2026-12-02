#!/usr/bin/env python3
"""Research dump for the 7-mould-types selection blog: FAQ questions +
size-bearing sentences from the 7 source product pages (zero-fabrication)."""
import re, html, json

TARGETS = [
    "paver-block-moulds", "kerbstone-moulds", "drainage-channel-moulds",
    "manhole-cover-moulds", "concrete-spacer-block-moulds",
    "slope-protection-moulds", "breeze-block-moulds",
]

for slug in TARGETS:
    h = open(f"products/{slug}.html").read()
    print("#" * 30, slug)
    for blk in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', h, re.S
    ):
        try:
            d = json.loads(blk)
        except json.JSONDecodeError:
            continue
        if isinstance(d, dict) and d.get("@type") == "FAQPage":
            for q in d["mainEntity"]:
                ans = re.sub(r"\s+", " ", q["acceptedAnswer"]["text"])
                print(f"  Q: {q['name']}")
                print(f"     {ans[:240]}")
    # size-bearing visible sentences (cm/mm/Ø/range)
    txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)))
    seen = set()
    for sent in re.split(r"(?<=[.。])\s+", txt):
        if re.search(r"\d", sent) and re.search(r"cm|mm|Ø|m\b|cycle|mm\b", sent):
            s = sent.strip()
            key = s[:60]
            if key not in seen and 20 < len(s) < 260:
                seen.add(key)
                print("  S:", s[:230])
    print()
