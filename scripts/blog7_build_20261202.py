#!/usr/bin/env python3
"""Build the '7 concrete mould types' selection blog (GEO list-type article).

All sizes/cycle counts/pitfalls are sourced from the 7 product pages' own
copy and FAQ (dumped via blog7_research_20261202.py). Nothing is invented.
Output: blog/seven-concrete-mould-types-precast-factory.html
Idempotent: refuses to overwrite an existing target unless --force.
"""
import sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = "seven-concrete-mould-types-precast-factory"
OUT = ROOT / "blog" / f"{SLUG}.html"

TITLE = "The 7 Concrete Mould Types Every Precast Factory Needs in 2027"
META_DESC = ("A practical selection list of the seven core plastic mould families "
             "for a precast concrete factory — paver, kerbstone, drainage channel, "
             "manhole, rebar spacer, slope protection and landscape moulds — with real "
             "size ranges, PP vs ABS choices and one ordering pitfall per type.")
CANON = f"https://zhihuamoulds.com/blog/{SLUG}"
OG_IMG = ("https://zhihuamoulds.com/assets/products/concrete-spacer-block-moulds/"
          "bar-strip-spacer-mould-20x3x3cm-1out10.jpg")

# 7 rows for the semantic comparison table (figures verified on source pages)
TABLE = [
    ("Paver block", "Sidewalks, plazas, driveways, fire lanes",
     "PP default; ABS for crisp patterned faces", "150+ pour cycles",
     "Thickness = duty: 4–5 cm foot, 6 cm road, 8 cm occasional vehicles"),
    ("Kerbstone / curbstone", "Road edges, medians, sidewalk borders",
     "PP high-volume; ABS to hold a sharp chamfer", "150+ pour cycles",
     "Last size pair on a sloped unit is the two-end heights, not a tolerance"),
    ("Drainage channel & cover", "Stormwater ditches, trenches, municipal drains",
     "Injection PP flexes through demoulding; ABS for deep ribs", "150+ pour cycles",
     "Specify the INNER flow section (e.g. inner 30×30 cm), not outer size"),
    ("Manhole cover & frame", "Utility chambers, sewers, pedestrian access",
     "PP / ABS by section depth", "150+ pour cycles",
     "Quote finished slab size; no load class belongs to the plastic mould"),
    ("Rebar spacer / cover block", "Slabs, beams, columns, foundations rebar cover",
     "Reinforced PP standard; ABS for tight cavities", "150+ pour cycles",
     "State target cover thickness and the 1-out-N cavity count"),
    ("Slope protection / revetment", "River banks, canals, embankments, erosion control",
     "PP / ABS by block size and thickness", "150+ pour cycles",
     "A 16.2–15 cm pair is draft taper, not a ± tolerance"),
    ("Landscape (breeze block & tree ring)", "Screen walls, facades, garden edging, tree pits",
     "PP standard; ABS for deep fretwork", "150+ pour cycles",
     "Breeze blocks run 20×20 to 40×40 cm; tree pits 40–150 cm diameter"),
]

# Seven sections: (H2, what-is, sizes, material, pitfall, product slug, link label)
SECTIONS = [
    ("1. Paver Block Moulds — the volume workhorse",
     "Paver block moulds cast the solid colored tiles and hollow permeable units that cover "
     "most sidewalk, plaza and driveway projects. The same family includes grass-grid parking "
     "units, tactile blister and strip tiles for accessibility, interlocking I/H-shaped pavers "
     "and decorative patterned tiles.",
     "Catalogue moulds cover 25–30 cm square and interlocking pavers 5–6 cm thick for municipal "
     "sidewalks, heavy interlockers 6–8 cm thick for community roads, and thin 2–3 cm overlay "
     "pavers for resurfacing. Hollow permeable hexagons run about 12.5–13.5 cm outer with a "
     "5–5.5 cm planting hole. A single 1-out-9 tool can cast nine 10×10 cm tiles per pour.",
     "PP is the default and flexes cleanly through 150+ pour cycles. ABS is chosen where a deep "
     "pattern, sharp arris or fine anti-slip groove has to stay precise over long production runs.",
     "Thickness equals duty. Don't pave a driveway with 3 cm veneer pavers — those are bonded "
     "overlays for old pavement, not structural slabs. Use 6 cm minimum for community roads and "
     "8 cm where occasional vehicle loads apply.",
     "paver-block-moulds", "Concrete Paver Block Moulds"),

    ("2. Kerbstone & Curbstone Moulds — road-edge discipline",
     "Kerbstone (British) or curbstone (American) moulds produce the road-edge units that "
     "separate carriageway from footway: slope, S-type, L-type, line-profile, chamfered and "
     "radius kerbs, plus corner and elbow pieces.",
     "Catalogue sections span roughly 25×20 to 50×35 cm across the profile families, including "
     "S-type units from 30×29 to 50×35 cm and an S-type drainage kerb at 49.5×29×20 cm with a "
     "12×1.5 cm notch and a Ø4.2–3 cm hole. Water-barrier kerbs such as the 50×13×10 cm tool are "
     "often 1-out-2, casting two pieces per pour.",
     "Plain high-volume runs use PP; ABS keeps a chamfered or sloped top arris sharp across many "
     "cycles. Both materials reach 150+ pour cycles with normal demoulding.",
     "On a sloped kerb the last pair, for example 18–7 cm, is the height at the high and low "
     "ends of the same unit — the built-in drainage fall, not a tolerance or a size range. And a "
     "“30-30” corner is 30 cm along each face, not a 30×30 cm plan size; corners must share the "
     "straight run's profile family or the faces won't align.",
     "kerbstone-moulds", "Kerbstone & Curbstone Moulds"),

    ("3. Drainage Channel & Cover Moulds — specify the waterway",
     "This family covers U-drain channel moulds, trench and drainage cover moulds, ditch slabs, "
     "side-ditch parts and catch-basin components for municipal roads, highways, industrial parks "
     "and stormwater systems. Larger trapezoidal ditches use assembled base slab, handed side "
     "slabs and coping pieces rather than one-piece channels.",
     "A representative U-drain such as the 50×48×38 cm tool is specified by its inner 30×30 cm "
     "flow section. Assembled trapezoidal liners run from a 100 cm opening up to the 2025-series "
     "180 / 240 / 320 cm cross-sections.",
     "Injection-moulded PP flexes under demoulding and vibration stress, which is how these tools "
     "reach 150+ pour cycles; ABS is used for large panels with deep ribs and tight notches that "
     "need extra stiffness.",
     "Always specify the INNER flow section. “Inner 30×30” means a 30×30 cm waterway; quoting only "
     "the mould's outer dimensions leaves the actual hydraulic capacity ambiguous. For assembled "
     "ditches, remember the side slabs are handed left and right.",
     "drainage-channel-moulds", "Drainage Channel & Cover Moulds"),

    ("4. Manhole Cover & Frame Moulds — chamber access, honestly specified",
     "These moulds produce precast concrete manhole and sewer covers and well frames: square "
     "50×50×6 cm covers, rectangular 60×40×6 cm units, a round five-hole sewer cover Ø80×5.5 cm, "
     "a cover-plus-frame set and a Ø68 cm round well frame.",
     "The Ø68×10 cm round frame mould gives a Ø61 cm clear opening — it is the clear opening, not "
     "the outer diameter, that must match the shaft below. On the five-hole Ø80 cm cover the cast "
     "voids are Ø22×4 and Ø20×3.",
     "PP and ABS are selected by section depth and detail; every tool is injection moulded and "
     "rated for 150+ pour cycles.",
     "Two traps here. First, quote the finished slab size you need (diameter or length × width, "
     "then thickness) — the dimensions shown are finished cover sizes, not the mould's outer size. "
     "Second, never ask a mould maker to mark a standard traffic load class on the tool: load "
     "capacity belongs to your concrete mix, reinforcement and slab thickness, not to the plastic "
     "mould. The 6 cm and 5.5 cm covers in this range are typical pedestrian and light-utility "
     "sections unless your own engineering design says otherwise.",
     "manhole-cover-moulds", "Manhole Cover & Frame Moulds"),

    ("5. Rebar Spacer & Cover Block Moulds — the highest-cavity tooling",
     "Spacer and cover-block moulds cast the small elements that hold rebar at the specified "
     "concrete cover in slabs, beams, columns, walls and foundations: saddle spacers, bar strips, "
     "plum-blossom and round-disc covers, slot inserts and concrete test specimens.",
     "The catalogue holds 72 qualified moulds across 11 categories covering roughly 5 mm to 100 mm "
     "rebar cover, with 1-out-N cavity layouts up to 1-out-100 per pour (common examples include "
     "1-out-25, 1-out-36 and 1-out-42).",
     "Every spacer tool is injection moulded from reinforced PP or ABS on in-house steel moulds. "
     "Reinforced PP is the standard because it flexes slightly for demoulding and withstands "
     "concrete alkalinity across 150+ cycles; thermoformed or 3D-printed alternatives cannot match "
     "the dimensional consistency.",
     "State the target cover thickness and the 1-out-N count together. Comparing two quotations "
     "on mould price alone misleads: a 1-out-100 tool at a higher sticker price can deliver a far "
     "lower cost per finished spacer because it produces many more blocks per cycle.",
     "concrete-spacer-block-moulds", "Rebar Spacer & Cover Block Moulds"),

    ("6. Slope Protection & Revetment Moulds — erosion control on banks",
     "Slope protection moulds produce the revetment and ecological blocks used on river banks, "
     "canal linings, road and railway embankments, reservoir slopes and erosion-control projects, "
     "including hollow grass-planting blocks, interlocking and dovetail units.",
     "The 21-catalogue range spans 29–59 cm long, 15–44 cm wide and 5–24 cm thick. Heavy "
     "river-channel sections reach 24 cm thick with 3–4 cm drainage holes; hydraulic capping blocks "
     "close the top of a slope (for example a 45×36.9×10 cm unit with a 35 cm top face).",
     "PP and ABS are chosen from block shape, quantity and demoulding direction; large or deeply "
     "profiled blocks favour ABS for stiffness, and all catalogue tools are rated for 150+ pour "
     "cycles.",
     "A quoted pair such as 16.2–15 cm is the draft taper between the two faces — the block is "
     "16.2 cm on one face and 15 cm on the other so it releases from the mould. It is not a "
     "“±0.6 cm” tolerance. Also, two blocks with identical outer size can differ from roughly 25% "
     "to 35% open area, so specify the planting/drainage ratio explicitly.",
     "slope-protection-moulds", "Slope Protection & Revetment Moulds"),

    ("7. Landscape Moulds — breeze blocks, tree rings and garden edging",
     "The landscape family covers decorative breeze (screen) blocks for walls and ventilated "
     "facades, tree rings and tree-pit surrounds, stepping stones and planter edging. It is the "
     "showcase range that also serves privacy partitions, garden walls and balcony infills.",
     "Breeze blocks run from 20×20×6 cm to 40×40×7 cm across 48 pattern designs (the 20×20 format "
     "alone carries 26 designs); custom patterns can be cut from a CAD file or sketch in about "
     "10–15 days. Tree-ring moulds cover tree pits from 40 cm to 150 cm diameter across 48 "
     "qualified moulds.",
     "PP handles standard screen and edging units for 150+ cycles; ABS is preferred for deep "
     "fretwork and three-in-one mini blocks where fine openings must hold their shape.",
     "Breeze block size is the finished wall unit face — don't confuse the 20×20 cm screen block "
     "with structural masonry. For tree rings, quote the target tree-pit diameter and remember a "
     "modular ring is built from straight, elbow and corner segments, so confirm the segment count "
     "per full circle before ordering.",
     "breeze-block-moulds", "Breeze Block & Decorative Screen Moulds"),
]

FAQ = [
    ("What is the minimum order quantity for these mould families?",
     "Standard catalogue moulds have no strict MOQ and mixed-SKU orders are welcome across all "
     "seven families. OEM tooling depends on profile complexity; send sizes, quantities and "
     "destination port for an FOB Ningbo / Shanghai quotation."),
    ("What is the typical lead time?",
     "Catalogue moulds typically ship 15–30 days after drawing approval. Custom OEM patterns, such "
     "as a new breeze-block design cut from CAD, can be tooled in about 10–15 days for the pattern "
     "stage, with full production timing confirmed against complexity."),
    ("How long does an injection PP or ABS mould last?",
     "Every catalogue tool is rated for 150+ concrete pour cycles under normal demoulding practice. "
     "Realistic counts vary with care, concrete mix and demoulding technique; injection-moulded PP "
     "flexes under vibration and demoulding stress, which is what lets it survive repeated cycles."),
    ("How do I choose between PP and ABS?",
     "PP is the flexible default for high-volume plain production and demoulding ease. ABS is "
     "stiffer and holds sharp arrises, deep patterns, fine grooves and large ribbed panels more "
     "precisely over long runs — for example patterned paver faces, chamfered kerbs and large "
     "bridge or screen components."),
    ("Can you make OEM moulds from our own drawings?",
     "Yes. Send the finished-component drawing, section profile, sample photo or CAD file. "
     "In-house steel tools are built to the drawing, first-article samples follow in about 15–30 "
     "days after approval, and logos, letters or utility markings can be engraved before the mould "
     "is cut."),
    ("Can different mould types be shipped together in one container?",
     "Yes. Mixed-SKU loading is standard, with 20'/40' containers plus flat-rack and open-top "
     "options for long items such as fence-post moulds. Container loading is planned around the "
     "longest piece in the order, and export markets currently span 30+ countries."),
]


def table_html():
    rows = ["<div class=\"spec-table-wrap\">",
            "<table class=\"spec-table\">",
            "<thead><tr><th>Mould type</th><th>Typical application</th>"
            "<th>Material (PP/ABS)</th><th>Cycle life</th><th>Key spec to check</th></tr></thead>",
            "<tbody>"]
    for r in TABLE:
        rows.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    rows.append("</tbody></table></div>")
    return "".join(rows)


def sections_html():
    out = []
    for h2, what, sizes, material, pitfall, slug, label in SECTIONS:
        out.append(f"""
  <h2>{h2}</h2>
  <p><strong>What it is.</strong> {what}</p>
  <p><strong>Typical sizes and specs.</strong> {sizes}</p>
  <p><strong>PP or ABS, and why.</strong> {material}</p>
  <p><strong>Buyer pitfall.</strong> {pitfall}</p>
  <p>→ See the full range: <a href="../products/{slug}">{label}</a></p>""")
    return "\n".join(out)


def faq_html():
    items = "\n".join(
        f'      <div class="faq-item"><h3 class="faq-question">{q}</h3>'
        f'<p class="faq-answer">{a}</p></div>' for q, a in FAQ)
    return f'  <h2>Frequently Asked Questions</h2>\n      <div class="faq-accordion">\n{items}\n      </div>'


def faq_schema():
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQ]}


def build():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"refuse to overwrite existing {OUT} (use --force)")
    article_schema = {
        "@context": "https://schema.org", "@type": "Article",
        "headline": TITLE,
        "author": {"@type": "Organization", "name": "Zhihua Moulds"},
        "publisher": {"@type": "Organization", "name": "Zhihua Moulds",
                      "logo": {"@type": "ImageObject",
                               "url": "https://zhihuamoulds.com/assets/logo.png"}},
        "datePublished": "2026-12-02", "dateModified": "2026-12-02",
        "image": OG_IMG, "mainEntityOfPage": CANON,
        "about": ["Precast concrete moulds", "Paver moulds", "Kerbstone moulds",
                  "Drainage channel moulds", "Manhole cover moulds",
                  "Rebar spacer moulds", "Slope protection moulds",
                  "Breeze block moulds", "PP vs ABS moulds"]}
    breadcrumb = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home",
             "item": "https://zhihuamoulds.com/"},
            {"@type": "ListItem", "position": 2, "name": "Blog",
             "item": "https://zhihuamoulds.com/blog"},
            {"@type": "ListItem", "position": 3, "name": TITLE, "item": CANON}]}
    related = "".join(
        f'<a href="../products/{slug}">{label}</a>'
        for _, _, _, _, _, slug, label in SECTIONS)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{META_DESC}">
<meta name="keywords" content="concrete mould types, precast factory moulds, plastic concrete moulds, paver mould, kerbstone mould, drainage channel mould, manhole cover mould, rebar spacer mould, slope protection mould, breeze block mould, PP vs ABS mould">
<link rel="canonical" href="{CANON}">
<link rel="alternate" hreflang="en" href="{CANON}">
<link rel="alternate" hreflang="zh-CN" href="{CANON}?lang=zh">
<link rel="alternate" hreflang="x-default" href="{CANON}">
<meta property="og:title" content="{TITLE} — Zhihua Moulds">
<meta property="og:description" content="{META_DESC}">
<meta property="og:type" content="article">
<meta property="og:url" content="{CANON}">
<meta property="og:image" content="{OG_IMG}">
<link rel="icon" type="image/x-icon" href="../assets/favicon.ico">
<link rel="stylesheet" href="../styles.css">
<style>
.article-content .faq-item, .blog-content .faq-item {{ background: #f5f8fc; border: 1px solid #dbe5f0; border-radius: 12px; padding: 1.1rem 1.4rem; margin-bottom: 0.8rem; }}
.article-content .faq-question, .blog-content .faq-question {{ color: #0a4396; font-size: 1.05rem; font-weight: 600; margin: 0 0 0.5rem 0; position: relative; padding-right: 2rem; cursor: pointer; }}
.article-content .faq-question::after, .blog-content .faq-question::after {{ content: "+"; position: absolute; right: 0; top: 0; color: #0a4396; font-size: 1.3rem; }}
.article-content .faq-item.open .faq-question::after, .blog-content .faq-item.open .faq-question::after {{ content: "\\2212"; }}
.article-content .faq-answer, .blog-content .faq-answer {{ color: #33415c; font-size: 0.95rem; line-height: 1.65; margin: 0; }}
.article-content .faq-accordion.collapsible .faq-answer, .blog-content .faq-accordion.collapsible .faq-answer {{ display: none; }}
.article-content .faq-accordion.collapsible .faq-item.open .faq-answer, .blog-content .faq-accordion.collapsible .faq-item.open .faq-answer {{ display: block; }}
</style>
<script type="application/ld+json">{json.dumps(article_schema, ensure_ascii=False, indent=1)}</script>
<script type="application/ld+json">{json.dumps(breadcrumb, ensure_ascii=False, indent=1)}</script>
<script type="application/ld+json">{json.dumps(faq_schema(), ensure_ascii=False, indent=1)}</script>
</head>
<body class="page-transition">
<div class="utility-bar">
  <div class="container">
    <a href="mailto:anna@zhihuamoulds.com">📧 anna@zhihuamoulds.com</a>
    <a href="tel:+8616621391202">☎️ Phone: +86 166 2139 1202</a>
    <a href="https://wa.me/8616621391202" target="_blank" rel="noopener">💬 WhatsApp: +86 166 2139 1202</a>
    <button class="lang-switch" data-lang="zh">中文</button>
  </div>
</div>
<header class="site-header"><nav class="navbar container"><a href="/" class="logo-link"><picture><source srcset="../assets/logo.webp" type="image/webp"><img src="../assets/logo.png" alt="Zhihua Moulds Logo" width="42" height="42"></picture><span class="logo-text">Zhihua Moulds</span></a><div class="nav-links"><a href="/" data-i18n="nav.home">Home</a><a href="../about.html" data-i18n="nav.about">About</a><a href="../products.html" data-i18n="nav.products">Products</a><a href="../industries.html" data-i18n="nav.industries">Industries</a><a href="../blog.html" class="active">Blog</a><a href="../resources.html">Resources</a><a href="../contact.html?lead_intent=request_quote" data-i18n="nav.contact">Contact</a><a href="../contact.html?lead_intent=request_quote" class="btn-quote" data-lead-intent="request_quote" data-i18n="nav.getQuote">Get a Quote</a></div><button class="hamburger" aria-label="Toggle menu"><span></span><span></span><span></span></button></nav></header>
<section class="blog-hero"><div class="container"><h1 class="fade-in">{TITLE}</h1><p class="fade-in" style="font-size:18px;color:#94a3b8;max-width:760px;margin:20px auto;">{META_DESC}</p></div></section>
<section class="section"><div class="container article-layout"><article class="article-content fade-in">

  <p>Most precast concrete factories run seven core mould families — <strong>paver, kerbstone, drainage channel, manhole, rebar spacer, slope protection and landscape</strong> — and getting the right mix of standard tooling cuts mould-change downtime and covers the majority of municipal, infrastructure and landscaping orders without waiting on custom steelwork.</p>
  <p>This list is written for procurement managers, precast-plant owners and contractors planning tooling for 2027. Every size, cycle rating and pitfall below is taken from our own catalogue product pages and buyer FAQs, not estimates. Each section links to the full product range, and the comparison table gives you a one-page sourcing summary.</p>

  <h2>The seven mould families at a glance</h2>
  {table_html()}
  <p>All seven families are injection moulded in PP or ABS on in-house steel tools and share the same 150+ pour-cycle rating under normal demoulding practice. The differences that matter are the duty spec, the dimension convention and the material choice — the rest of the article works through each one.</p>
{sections_html()}

  <h2>How to order the right set in one enquiry</h2>
  <p>Across all seven families the fastest quotation comes from the same four inputs: the finished component size (not the mould's outer size), the application or duty, the target quantity including any 1-out-N preference, and the destination port. Add a section drawing or marked photo where a profile is project-specific — two kerbs both called “slope kerb” can differ by 10 cm in width, so a name alone is never enough.</p>

  <div class="related-link-grid" style="margin-top:32px">
    {related}
  </div>

  {faq_html()}

  <div class="quote-panel" style="margin-top:36px">
    <h3>Planning tooling for 2027?</h3>
    <p>Send your component list, drawings or marked photos with sizes and quantities. We will match catalogue moulds across all seven families or quote OEM tooling, with FOB Ningbo / Shanghai pricing and mixed-SKU container loading.</p>
    <a href="../contact.html?lead_intent=request_quote" class="btn-primary" data-lead-intent="request_quote">Send Inquiry</a>
    <a href="https://wa.me/8616621391202" target="_blank" rel="noopener" class="btn-secondary btn-whatsapp-inline">WhatsApp Now</a>
  </div>

</article></div></section>
<footer class="site-footer"><div class="container footer-grid"><div><picture><source srcset="../assets/logo.webp" type="image/webp"><img src="../assets/logo.png" alt="Zhihua Moulds" width="42" height="42"></picture><p>Jiaxing Zhihua Technology Co., Ltd. — precast concrete mould manufacturer since 2015.</p></div><div><h4>Products</h4><a href="../products.html">All Products</a><a href="../products/concrete-spacer-block-moulds.html">Spacer Moulds</a><a href="../products/kerbstone-moulds.html">Kerbstone Moulds</a><a href="../products/paver-block-moulds.html">Paver Moulds</a></div><div><h4>Company</h4><a href="../about.html">About</a><a href="../industries.html">Industries</a><a href="../blog.html">Blog</a><a href="../resources.html">Resources</a><a href="../copyright.html">Copyright &amp; Image Use</a></div><div><h4>Contact</h4><a href="mailto:anna@zhihuamoulds.com">anna@zhihuamoulds.com</a><a href="tel:+8616621391202">+86 166 2139 1202</a><a href="https://wa.me/8616621391202" target="_blank" rel="noopener">WhatsApp</a><a href="https://whatsapp.com/channel/0029VbDTGESGk1FyLmfP0n1q" target="_blank" rel="noopener">📣 WhatsApp Channel</a></div></div><div class="container footer-bottom"><p>&copy; 2026 Jiaxing Zhihua Technology Co., Ltd. All rights reserved. · <a href="../copyright.html" style="color:inherit;text-decoration:underline">Copyright &amp; Image Use</a></p></div></footer>
<script src="../main.js?v=20261011-turnstile-fallback"></script>
<script>
document.addEventListener('DOMContentLoaded', function () {{
  document.querySelectorAll('.faq-accordion').forEach(function (acc) {{
    acc.classList.add('collapsible');
    acc.querySelectorAll('.faq-item').forEach(function (item) {{
      var q = item.querySelector('.faq-question');
      if (!q) return;
      q.style.cursor = 'pointer';
      q.addEventListener('click', function () {{ item.classList.toggle('open'); }});
    }});
  }});
}});
</script>
<a href="https://wa.me/8616621391202" target="_blank" rel="noopener" class="whatsapp-float" aria-label="Contact on WhatsApp">💬</a></body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT), len(html), "bytes")


if __name__ == "__main__":
    build()
