#!/usr/bin/env python3
"""Patch llms-full.txt: inject a 'Key Specs at a Glance' section into each
product block, sourced from that page's .geo-facts dl. Idempotent.
Guides and non-product content are untouched."""
import re, glob, html as H
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LLMS = ROOT / "llms-full.txt"
MARK = "## Key Specs at a Glance"


def facts_from_page(path):
    h = path.read_text(encoding="utf-8")
    i = h.find('class="section geo-facts"')
    if i < 0:
        return None
    seg = h[i:h.find("</section>", i)]
    rows = []
    for dt, dd, small in re.findall(
        r"<dt>(.*?)</dt><dd>(.*?)(?:<small>(.*?)</small>)?</dd>", seg
    ):
        line = f"- {H.unescape(dt)}: {H.unescape(dd)}"
        if small:
            line += f" — {H.unescape(small)}"
        rows.append(line)
    return MARK + "\n" + "\n".join(rows)


def main():
    text = LLMS.read_text(encoding="utf-8")
    # split into sections starting at "# Product:" / "# Guide:" etc.
    parts = re.split(r"(?=^# (?:Product|Guide|Blog):)", text, flags=re.M)
    head, *sections = parts
    out = [head]
    patched, skipped = 0, 0
    for sec in sections:
        m = re.match(r"# (Product|Guide|Blog): (.*?)\nURL: (\S+)", sec)
        if not m or m.group(1) != "Product":
            out.append(sec)
            skipped += 1
            continue
        url = m.group(3)
        slug = url.rstrip("/").split("/")[-1]
        page = ROOT / "products" / f"{slug}.html"
        if not page.exists():
            out.append(sec)
            skipped += 1
            continue
        if MARK in sec:
            out.append(sec)  # already patched
            skipped += 1
            continue
        block = facts_from_page(page)
        if not block:
            out.append(sec)
            skipped += 1
            continue
        # insert after the URL line (first newline end)
        url_end = sec.find("\n", sec.find("URL:"))
        sec = sec[:url_end + 1] + "\n" + block + "\n" + sec[url_end + 1:]
        out.append(sec)
        patched += 1
    LLMS.write_text("".join(out), encoding="utf-8")
    print(f"patched products={patched} untouched sections={skipped}")


if __name__ == "__main__":
    main()
