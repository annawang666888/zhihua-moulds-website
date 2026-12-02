#!/usr/bin/env python3
"""Zero-fabrication audit for the 7-mould-types blog.
Every numeral in the blog must appear on at least one of the 7 source product
pages (normalized text). Reports any numeric token with no source hit."""
import re, glob, html

BLOG = "blog/seven-concrete-mould-types-precast-factory.html"
SOURCES = [
    "paver-block-moulds", "kerbstone-moulds", "drainage-channel-moulds",
    "drainage-collection-channel-moulds", "manhole-cover-moulds",
    "concrete-spacer-block-moulds", "slope-protection-moulds",
    "breeze-block-moulds", "tree-ring-moulds",
]


def norm(path):
    h = open(path, encoding="utf-8").read()
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return re.sub(r"\s+", " ", t).lower()


corpus = " ".join(norm(f"products/{s}.html") for s in SOURCES)
blog = norm(BLOG)

# numerals in blog body (strip schema/nav noise by scanning article tag only)
raw = open(BLOG, encoding="utf-8").read()
article = raw[raw.find("<article"):raw.find("</article>")]
article_text = html.unescape(re.sub(r"<[^>]+>", " ", article))
article_text = re.sub(r"\s+", " ", article_text)
compact_corpus = corpus.replace(" ", "").replace("–", "-")

# year tokens are editorial, not product specs
years = set(re.findall(r"\b20\d{2}\b", article_text))
# extract numeric tokens incl units and ranges
tokens = set(re.findall(r"\d+(?:\.\d+)?(?:\s?[–-]\s?\d+(?:\.\d+)?)?\s?(?:cm|mm|m|%)?",
                        article_text))
missing = []
for tok in sorted(tokens, key=lambda x: (len(x), x)):
    core = tok.strip().replace("–", "-").replace(" ", "")
    if core.rstrip("cmm%") in years or core in years:
        continue  # editorial year, not a spec
    # each bare number must appear somewhere in the source corpus
    bare = re.findall(r"\d+(?:\.\d+)?", core)
    if bare and not all(b in compact_corpus for b in bare):
        missing.append(tok.strip())

print(f"numeric tokens checked: {len(tokens)}")
if missing:
    print("MISSING FROM SOURCE PAGES:")
    for m in missing:
        print("  ✗", repr(m))
else:
    print("ALL NUMERIC TOKENS VERIFIED against source pages")

# structural checks
checks = {
    "one canonical": raw.count('rel="canonical"') == 1,
    "no .html product/blog links in article": not re.search(
        r'href="\.\./(?:products|blog)/[^"]*\.html', article),
    "FAQ items = 6": raw.count('class="faq-item"') == 6,
    "FAQPage schema present": '"FAQPage"' in raw,
    "Article schema present": '"@type": "Article"' in raw,
    "Breadcrumb schema present": '"BreadcrumbList"' in raw,
    "semantic table": raw.count("<table") == 1 and raw.count("</table>") == 1,
    "7 section H2 + at-glance + ordering + FAQ H2": raw.count("<h2>") == 10,
    "7 product links": len(re.findall(r'href="\.\./products/[a-z-]+"', raw)) >= 14,
    "faq js present": "faq-accordion" in raw and "addEventListener" in raw,
}
bad = [k for k, ok in checks.items() if not ok]
for k, ok in checks.items():
    print(("✓ " if ok else "✗ ") + k)
print("AUDIT:", "PASS" if not missing and not bad else f"FAIL {bad}")
