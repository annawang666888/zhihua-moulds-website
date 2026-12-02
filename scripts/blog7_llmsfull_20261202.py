#!/usr/bin/env python3
"""Append the 7-mould-types blog as a Guide section in llms-full.txt.
Extracts visible article text (headings, paragraphs, table, FAQ) to clean
markdown-ish plain text. Idempotent."""
import re, html as H
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT / "blog" / "seven-concrete-mould-types-precast-factory.html"
LLMS = ROOT / "llms-full.txt"
SLUG = "seven-concrete-mould-types-precast-factory"
URL = f"https://zhihuamoulds.com/blog/{SLUG}"
TITLE = "The 7 Concrete Mould Types Every Precast Factory Needs in 2027"


def clean(fragment):
    # links -> keep anchor text
    fragment = re.sub(r"<a [^>]*>(.*?)</a>", r"\1", fragment, flags=re.S)
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    out = []
    # table handling
    def table_repl(m):
        rows = re.findall(r"<tr>(.*?)</tr>", m.group(0), re.S)
        lines = []
        for r in rows:
            cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in cells]
            lines.append(" | ".join(H.unescape(c) for c in cells))
        return "\n".join(lines)
    fragment = re.sub(r"<table.*?</table>", table_repl, fragment, flags=re.S)
    # block tags -> newlines
    fragment = re.sub(r"</(p|div|h1|h2|h3|h4|li|tr)>", "\n", fragment)
    fragment = re.sub(r"<h2[^>]*>", "\n## ", fragment)
    fragment = re.sub(r"<h3[^>]*>", "\n## ", fragment)
    fragment = re.sub(r"<li[^>]*>", "- ", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    fragment = H.unescape(fragment)
    for line in fragment.split("\n"):
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            out.append(line)
    return "\n\n".join(out)


def main():
    txt = LLMS.read_text(encoding="utf-8")
    if URL in txt:
        print("llms-full.txt: guide already present")
        return
    h = BLOG.read_text(encoding="utf-8")
    article = h[h.find("<article"):h.find("</article>")]
    body = clean(article)
    section = f"\n---\n\n# Guide: {TITLE}\nURL: {URL}\n\n{body}\n"
    LLMS.write_text(txt.rstrip("\n") + "\n" + section, encoding="utf-8")
    print("llms-full.txt: appended guide section")


if __name__ == "__main__":
    main()
