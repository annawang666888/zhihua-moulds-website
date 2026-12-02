#!/usr/bin/env python3
"""Register the 7-mould-types blog into blog.html (top of Latest Articles),
sitemap.xml and llms.txt. Idempotent."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = "seven-concrete-mould-types-precast-factory"
CANON = f"https://zhihuamoulds.com/blog/{SLUG}"
TITLE = "The 7 Concrete Mould Types Every Precast Factory Needs in 2027"
SUMMARY = ("The seven core plastic mould families a precast concrete factory needs — "
           "paver, kerbstone, drainage, manhole, rebar spacer, slope protection and "
           "landscape — with real size ranges, PP vs ABS choices and one ordering "
           "pitfall per type.")

CARD = (
    f'    <!-- Blog Post - 7 Mould Types Selection List (Dec 2026) -->\n'
    f'    <article class="blog-post fade-in"><div class="blog-post-meta">'
    f'<span class="blog-date">December 2, 2026</span>'
    f'<span class="blog-category-tag">Buying Guide</span>'
    f'<span class="blog-read-time">9 min read</span></div>'
    f'<h3><a href="blog/{SLUG}">{TITLE}</a></h3>'
    f'<p>{SUMMARY}</p>'
    f'<a href="blog/{SLUG}" class="blog-read-more">Read More →</a></article>\n\n'
)

ANCHOR = '    <!-- Blog Post - Mould Reuse Cycles (Aug 2026) -->'


def reg_blog_html():
    p = ROOT / "blog.html"
    h = p.read_text(encoding="utf-8")
    if SLUG in h:
        print("blog.html: already present")
        return
    if ANCHOR not in h:
        raise SystemExit("blog.html anchor not found")
    h = h.replace(ANCHOR, CARD + ANCHOR, 1)
    p.write_text(h, encoding="utf-8")
    print("blog.html: inserted top card")


def reg_sitemap():
    p = ROOT / "sitemap.xml"
    h = p.read_text(encoding="utf-8")
    if SLUG in h:
        print("sitemap.xml: already present")
        return
    url = (f'  <url><loc>{CANON}</loc><lastmod>2026-12-02</lastmod>'
           f'<changefreq>monthly</changefreq><priority>0.7</priority></url>\n')
    # insert before closing urlset
    idx = h.rfind("</urlset>")
    h = h[:idx] + url + h[idx:]
    p.write_text(h, encoding="utf-8")
    print("sitemap.xml: added URL")


def reg_llms():
    p = ROOT / "llms.txt"
    h = p.read_text(encoding="utf-8")
    if SLUG in h:
        print("llms.txt: already present")
        return
    line = f"- [{TITLE}]({CANON}): {SUMMARY}\n"
    # find the guides section: insert after the first guide-looking bullet.
    marker = "## Buyer Guides & Blog"
    idx = h.find(marker)
    if idx < 0:
        # fall back: insert before first "- [" bullet
        idx = h.find("- [")
    nl = h.find("\n", idx)
    h = h[:nl + 1] + line + h[nl + 1:]
    p.write_text(h, encoding="utf-8")
    print("llms.txt: added guide bullet")


if __name__ == "__main__":
    reg_blog_html()
    reg_sitemap()
    reg_llms()
