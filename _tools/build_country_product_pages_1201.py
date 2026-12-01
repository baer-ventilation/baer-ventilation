#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build dedicated Saudi Arabia / Iraq PRODUCT pages (EN + AR), wire internal links, sitemap, redirects, llms.txt.

Idempotent: re-running after a successful run makes zero changes.
Usage: python _tools/build_country_product_pages_1201.py [--dry-run]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-01"
BASE = "https://baer-ventilation.com"
DRY = "--dry-run" in sys.argv

SA_EN = "saudi-arabia-exhaust-fan-products"
IQ_EN = "iraq-exhaust-fan-products"
SA_AR = "ar/saudi-arabia-exhaust-fan-products"
IQ_AR = "ar/iraq-exhaust-fan-products"

ORG = {
    "@type": "Organization",
    "@id": BASE + "/#organization",
    "name": "BAER Ventilation",
    "legalName": "Zhejiang Baer Electrical Technology Co.,ltd",
    "url": BASE + "/",
    "sameAs": [
        "https://www.youtube.com/@BAERVentilation",
        "https://www.linkedin.com/company/baer-ventilation",
        "https://www.wikidata.org/wiki/Q141684694",
    ],
}


def path(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def read(rel):
    with open(path(rel), "rb") as f:
        return f.read().decode("utf-8").replace("\r\n", "\n")


def write(rel, text):
    assert "\r" not in text
    with open(path(rel), "wb") as f:
        f.write(text.replace("\n", "\r\n").encode("utf-8"))


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


# ---------------------------------------------------------------- shared data
KLT_ROWS = [
    ("KLT-10B", "200×200", "160×160", "150", "30 W", "35 dB"),
    ("KLT-12B", "250×250", "205×205", "380", "30 W", "38 dB"),
    ("KLT-18B", "310×310", "245×245", "432", "40 W", "42 dB"),
    ("KLT-20B", "340×340", "290×290", "792", "80 W", "45 dB"),
    ("KLT-25B", "400×400", "330×330", "1,500", "120 W", "48 dB"),
    ("KLT-30B", "600×600", "480×480", "1,800", "120 W", "48 dB"),
]
PACK_ROWS = [
    ("KLT-10B", "20", "0.108", "18.05 kg", "150 m³/h"),
    ("KLT-12B", "12", "0.142", "14.55 kg", "380 m³/h"),
    ("KLT-18B", "10", "0.172", "16.00 kg", "432 m³/h"),
    ("KLT-20B", "8", "0.189", "16.70 kg", "792 m³/h"),
    ("KLT-25B", "4", "0.157", "12.50 kg", "1,500 m³/h"),
    ("KLT-30B", "1", "0.118", "6.25 kg", "1,800 m³/h"),
]


def table(headers, rows):
    out = ['<div class="table-scroll"><table>', "<thead><tr>" + "".join("<th>%s</th>" % h for h in headers) + "</tr></thead>", "<tbody>"]
    for r in rows:
        out.append("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


MODEL_TABLE = table(["Model", "Panel (mm)", "Cut-out (mm)", "Airflow (m³/h)", "Power", "Noise"], KLT_ROWS)
PACK_TABLE = table(["Model", "Pieces / carton", "CBM / carton", "Gross / carton", "Rated airflow"], PACK_ROWS)

CSS_EN = """  .hero{background:linear-gradient(135deg,#0f1f3d 0%,#1a3a6b 100%);color:#fff;padding:70px 20px 55px;text-align:center}
  .hero h1{font-size:clamp(22px,3.5vw,38px);font-weight:800;margin:0 0 14px;max-width:900px;margin-left:auto;margin-right:auto}
  .hero p{color:#CBD5E1;font-size:15px;max-width:780px;margin:0 auto}
  .body{max-width:1120px;margin:0 auto;padding:46px 20px 80px}
  .body h2{font-size:23px;font-weight:800;color:#1E293B;margin:46px 0 14px;border-left:4px solid #C0392B;padding-left:14px}
  .body h3{font-size:17px;font-weight:800;color:#1E293B;margin:26px 0 8px}
  .body p,.body li{color:#475569;font-size:15px;line-height:1.85}
  .lead{background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:18px 22px;margin:0 0 26px}
  .table-scroll{overflow-x:auto;margin:20px 0}
  table{width:100%;border-collapse:collapse;font-size:13px;min-width:660px}
  th{background:#0f1f3d;color:#fff;text-align:left;padding:10px 9px;white-space:nowrap}
  td{padding:9px;border-bottom:1px solid #E2E8F0;color:#475569}
  tbody tr:nth-child(even){background:#F8FAFC}
  .note{font-size:13px;color:#64748B;margin-top:10px}
  figure{margin:26px 0;text-align:center}
  figure img{max-width:100%;height:auto;border-radius:8px}
  figcaption{font-size:12.5px;color:#64748B;margin-top:8px}
  details{border:1px solid #E2E8F0;border-radius:8px;padding:14px 18px;margin:10px 0;background:#fff}
  summary{font-weight:700;color:#1E293B;cursor:pointer}
  details p{margin:12px 0 0}
  .warn{background:#FFF7ED;border:1px solid #FED7AA;border-radius:10px;padding:18px 22px;margin:22px 0}
  .cta{background:#0f1f3d;color:#fff;border-radius:12px;padding:28px;margin:44px 0 0;text-align:center}
  .cta a{display:inline-block;background:#C0392B;color:#fff;padding:11px 22px;border-radius:5px;text-decoration:none;font-weight:700;margin:6px}
  a{color:#1a3a6b}"""

CSS_AR = """  *{margin:0;padding:0;box-sizing:border-box;font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
  body{line-height:1.9;color:#1E293B;background:#fff}
  .hero{background:linear-gradient(135deg,#0f1f3d 0%,#7b1010 100%);color:#fff;padding:64px 20px 48px;text-align:center}
  .hero h1{font-size:clamp(24px,4vw,36px);font-weight:800;margin:0 0 14px;max-width:820px;margin-left:auto;margin-right:auto}
  .hero p{color:#dbe4f0;font-size:16px;max-width:700px;margin:0 auto}
  .body{max-width:900px;margin:0 auto;padding:44px 20px 70px}
  .body h2{font-size:22px;font-weight:800;color:#0f1f3d;margin:44px 0 14px;border-right:4px solid #C0392B;padding-right:14px}
  .body p,.body li{color:#475569;font-size:15px;line-height:1.9}
  .lead{background:#F4F7FB;border:1px solid #E2E8F0;border-radius:8px;padding:18px 22px;margin:0 0 24px}
  .table-scroll{overflow-x:auto;margin:20px 0}
  table{width:100%;border-collapse:collapse;font-size:14px;min-width:560px}
  th{background:#0f1f3d;color:#fff;padding:10px;text-align:right}
  td{padding:9px 10px;border-bottom:1px solid #E2E8F0;color:#475569}
  tbody tr:nth-child(even){background:#F8FAFC}
  .note{font-size:13px;color:#64748B;margin-top:10px}
  figure{margin:24px 0;text-align:center}
  figure img{max-width:100%;height:auto;border-radius:8px}
  figcaption{font-size:12.5px;color:#64748B;margin-top:8px}
  details{border:1px solid #E2E8F0;border-radius:8px;padding:14px 16px;margin-bottom:10px;background:#F8FAFC}
  summary{font-weight:700;cursor:pointer;color:#0f1f3d}
  details p{margin-top:10px;color:#475569}
  .warn{background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;padding:16px 20px;margin:22px 0}
  .cta{background:#0f1f3d;color:#fff;border-radius:12px;padding:32px 22px;text-align:center;margin:44px auto 0;max-width:900px}
  .cta a{display:inline-block;background:#C0392B;color:#fff;padding:11px 22px;border-radius:5px;text-decoration:none;font-weight:700;margin:6px}
  .header{display:flex;justify-content:space-between;align-items:center;padding:16px 24px;border-bottom:1px solid #eee;flex-wrap:wrap;gap:10px}
  .logo{font-size:20px;font-weight:800;color:#C0392B}
  .lang-switch a{padding:5px 12px;border:1px solid #222;text-decoration:none;color:#222;border-radius:4px;margin-left:6px;font-size:13px}
  nav a{margin:0 10px;text-decoration:none;color:#1E293B;font-size:14px;font-weight:600}
  .footer{background:#0f1f3d;color:#94A3B8;text-align:center;padding:30px 20px;font-size:13px;margin-top:40px}
  .footer a{color:#C0392B;text-decoration:none}
  @media(max-width:650px){.header{flex-direction:column;padding:1rem}}
  a{color:#1a3a6b}"""

HEADER_EN = """<header class="site-header">
  <div class="container" style="display:flex;align-items:center;justify-content:space-between;padding:16px 20px;">
    <a href="/" style="font-size:22px;font-weight:900;color:#C0392B;text-decoration:none;">BAER<span style="color:#1E293B;font-weight:400;font-size:14px;margin-left:6px;">VENTILATION</span></a>
    <nav style="display:flex;gap:24px;font-size:14px;font-weight:600;">
      <a href="/" style="color:#1E293B;text-decoration:none;">Home</a>
      <a href="/middle-east-exhaust-fan-supplier" style="color:#C0392B;text-decoration:none;">Middle East</a>
      <a href="/resources" style="color:#1E293B;text-decoration:none;">Resources</a>
      <a href="/#inquiry" style="background:#C0392B;color:#fff;padding:8px 18px;border-radius:5px;text-decoration:none;">Get Quote</a>
    </nav>
  </div>
</header>"""

FOOTER_EN = """<footer style="background:#0f1f3d;color:#94A3B8;text-align:center;padding:32px 20px;font-size:13px;">
  <p style="margin:0;">© 2026 BAER Ventilation · <a href="/" style="color:#C0392B;text-decoration:none;">baer-ventilation.com</a>
      · <a href="https://www.youtube.com/@BAERVentilation" target="_blank" rel="noopener" style="color:#E21E26;text-decoration:none;">YouTube</a> · <a href="https://www.linkedin.com/company/baer-ventilation" target="_blank" rel="noopener" style="color:#E21E26;text-decoration:none;">LinkedIn</a></p>
  <p style="margin:14px 0 0;font-size:12px;opacity:.85;"><a href="/privacy/" style="color:inherit;text-decoration:underline;">Privacy Policy</a> &middot; <a href="/privacy/#cookies" style="color:inherit;text-decoration:underline;">Cookie Notice</a> &middot; <a href="/verify/" style="color:inherit;text-decoration:underline;">Verify Our Company</a></p>
</footer>"""

HEADER_AR = """<header class="header">
  <div><a class="logo" href="/ar/">باير للتهوية</a><nav><a href="/ar/middle-east-exhaust-fan-supplier">الشرق الأوسط</a><a href="/ar/saudi-arabia-exhaust-fan-supplier">السعودية</a><a href="/ar/iraq-exhaust-fan-supplier">العراق</a></nav></div>
  <div class="lang-switch"><a href="@@ENURL@@" hreflang="en">English</a><a href="@@SELF@@" class="active" hreflang="ar">العربية</a></div>
</header>"""

FOOTER_AR = """<footer class="footer">
  <p>© 2026 BAER Ventilation · <a href="/ar/">baer-ventilation.com</a></p>
  <p><a href="/privacy/">سياسة الخصوصية</a> · <a href="/ar/verify/">التحقق من الشركة</a></p>
</footer>"""

PAGE_TMPL = """<!DOCTYPE html>
<html lang="@@LANG@@"@@DIR@@>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-0Y7GNF2D0H"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-0Y7GNF2D0H');</script>
<title>@@TITLE@@</title>
<meta name="description" content="@@DESC@@">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="@@CANON@@">
@@HREFLANG@@
<meta property="og:type" content="article">
<meta property="og:site_name" content="BAER Ventilation">
<meta property="og:locale" content="@@OGLOCALE@@">
<meta property="og:title" content="@@TITLE@@">
<meta property="og:description" content="@@DESC@@">
<meta property="og:url" content="@@CANON@@">
<meta property="og:image" content="@@BASE@@/images/baer-factory-gate.webp">
<meta name="twitter:card" content="summary_large_image">
@@LD@@
<style>
@@CSS@@
</style>
</head>
<body>
@@HEADER@@
<main>
<section class="hero"><h1>@@H1@@</h1><p>@@HERO@@</p></section>
<div class="body">
@@BODY@@
</div>
</main>
@@FOOTER@@
</body>
</html>
"""


def hreflangs(slug):
    en = slug[3:] if slug.startswith("ar/") else slug
    ar = slug if slug.startswith("ar/") else "ar/" + slug
    pairs = [("en", BASE + "/" + en), ("ar", BASE + "/" + ar), ("x-default", BASE + "/" + en)]
    return "\n".join('<link rel="alternate" hreflang="%s" href="%s">' % p for p in pairs)


def structured(slug, title, desc, product_name, product_sku, props, faqs, lang):
    if slug.startswith("ar/"):
        en_slug = slug[3:]
        crumbs = [("الرئيسية", BASE + "/ar/"), ("المنتجات", BASE + "/ar/products/"), (product_name, BASE + "/" + slug)]
    else:
        en_slug = slug
        crumbs = [("Home", BASE + "/"), ("Resources", BASE + "/resources"), (product_name, BASE + "/" + slug)]
    web = {
        "@context": "https://schema.org", "@type": "WebPage", "name": title,
        "description": desc, "url": BASE + "/" + slug, "inLanguage": lang,
        "dateModified": DATE, "about": {"@type": "Organization", "@id": ORG["@id"], "name": ORG["name"]},
    }
    prod = {
        "@context": "https://schema.org", "@type": "Product", "name": product_name,
        "sku": product_sku, "url": BASE + "/" + slug,
        "brand": {"@type": "Brand", "name": "BAER Ventilation"},
        "manufacturer": {"@type": "Organization", "@id": ORG["@id"], "name": ORG["name"], "legalName": ORG["legalName"]},
        "countryOfOrigin": "CN", "minimumOrderQuantity": 100,
        "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in props],
    }
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs
    ]}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)
    ]}
    return "\n".join([ld(ORG), ld(web), ld(prod), ld(faq), ld(crumb)])


def render(slug, lang, title, desc, h1, hero, body, css, header, footer, product_name, sku, props, faqs):
    t = PAGE_TMPL
    mapping = {
        "@@LANG@@": lang, "@@DIR@@": ' dir="rtl"' if lang == "ar" else "",
        "@@TITLE@@": title, "@@DESC@@": desc, "@@CANON@@": BASE + "/" + slug,
        "@@HREFLANG@@": hreflangs(slug), "@@OGLOCALE@@": "ar_SA" if lang == "ar" else "en_US",
        "@@LD@@": structured(slug, title, desc, product_name, sku, props, faqs, lang),
        "@@CSS@@": css, "@@HEADER@@": header.replace("@@SELF@@", BASE + "/" + slug).replace("@@ENURL@@", BASE + "/" + (slug[3:] if lang == "ar" else slug)),
        "@@H1@@": h1, "@@HERO@@": hero, "@@BODY@@": body, "@@FOOTER@@": footer, "@@BASE@@": BASE,
    }
    for k, v in mapping.items():
        t = t.replace(k, v)
    return t


# ---------------------------------------------------------------- EN Saudi
SA_FAQ = [
    ("Are the Saudi fans supplied in 220 V / 60 Hz?", "Saudi orders specify 220 V / 60 Hz at RFQ stage. BAER's standard KLT catalogue is 220 V / 50 Hz; the 60 Hz variant is confirmed per OEM order. State the frequency on every RFQ and never assume 50 Hz performance data applies unchanged."),
    ("What SABER document support does BAER give?", "BAER prepares the technical file, test reports, product photographs and factory information that an importer needs for SABER registration. BAER is not the certificate holder: the Saudi importer and the assessment body complete registration. CE, CB report, CCC and ISO 9001 documents are supplied for the exact model and voltage."),
    ("What motor duty suits a 50–55 °C site?", "BAER's Middle East guidance specifies motors rated at or above 50 °C where ambient air is 45–50 °C. If your measured site temperature reaches 50–55 °C, send the figure and duty cycle; BAER confirms the motor configuration before quoting. No blanket high-temperature rating is published."),
    ("Which models fit hotel and villa projects?", "KLT-10B (150 m³/h) and KLT-12B (380 m³/h) suit guest bathrooms and en-suites. KLT-18B (432 m³/h) and KLT-20B (792 m³/h) fit villas, utility rooms and short ducts. KLT-25B and KLT-30B are for larger kitchen or corridor loads. Always confirm the wall cut-out before ordering."),
    ("Is the MOQ really 100 pcs, and are prices published?", "MOQ is 100 pieces per model across the site. Prices are quoted per configuration and are not published. No fixed sea transit number is printed because carrier schedules and customs clearance vary; the agreed terms belong in the written quotation."),
]

SA_BODY = """<div class="lead">This is the product page, not another market overview. Our <a href="/saudi-arabia-exhaust-fan-supplier">Saudi Arabia supplier page</a> covers the market; this page maps a hotel or villa layout to a BAER model, an electrical specification and a document set. All figures below are the rated catalogue values — confirm the exact configuration at RFQ stage.</div>
<h2>Saudi Product Selection at a Glance</h2>
<p>Start with the room and the air change rate. The frequency and the cut-out then decide which catalogue model can actually be installed. The table is a starting map, not a substitute for an airflow calculation.</p>
""" + table(["Saudi application", "BAER family", "Typical model", "Rated airflow", "Confirm before ordering"], [
    ("Hotel guest bathroom", "KLT panel", "KLT-10B / KLT-12B", "150 / 380 m³/h", "Cut-out, sound target, 60 Hz supply"),
    ("Villa bathroom / utility room", "KLT panel", "KLT-18B / KLT-20B", "432 / 792 m³/h", "Duct length, grille free area"),
    ("Villa kitchen / small restaurant", "KLT panel or FA axial", "KLT-25B / KLT-30B", "1,500 / 1,800 m³/h", "Grease load, cleaning access"),
    ("Ducted corridor or bedroom", "BXF inline", "BXF series", "Per diameter", "Static pressure, access panel"),
]) + """
<p class="note">Work from the <a href="/exhaust-fan-airflow-calculation-guide">airflow calculation guide</a> first, then compare the <a href="/exhaust-fan-model-spec-quick-reference">model specification quick reference</a>. An inch label is a mounting format, not an airflow value.</p>
<figure><img src="/images/klt-series-lineup.webp" alt="Six KLT panel exhaust fan sizes lined up at the BAER factory" width="960" height="720" loading="lazy"><figcaption>KLT panel fans cover six mounting formats used in Saudi villas and hotels.</figcaption></figure>
<h2>Electrical Specification: 60 Hz Is the First Question</h2>
<p>Saudi Arabia is the 60 Hz Gulf market. Standard KLT stock is 220 V / 50 Hz; a Saudi order states 220 V / 60 Hz and BAER confirms 60 Hz motor availability and test data per order. Motor speed, airflow and noise can change with frequency, so a 50 Hz catalogue figure cannot be carried over without confirmation. Put the frequency in the RFQ, on the drawing and on the purchase order — the same value in three places prevents the most common Saudi specification error.</p>
<p>For the electrical package, state the supply tolerance, plug or terminal type, and whether thermal overload protection is required. The <a href="/exhaust-fan-60hz-gulf-voltage">60 Hz Gulf voltage guide</a> explains the market families: 220 V / 60 Hz for Saudi Arabia, 220–240 V / 50 Hz for other Gulf states. BAER also supplies the <a href="/middle-east-exhaust-fan-supplier">Middle East hub</a> for a country-by-country comparison.</p>
<h2>Heat Specification: 45–50 °C Ambient, ≥50 °C Motor Duty</h2>
<p>BAER's <a href="/exhaust-fan-middle-east-climate">Middle East climate guidance</a> uses 45–50 °C ambient air for Gulf selection and a motor rating of at least 50 °C. Dust loads the grille and reduces the effective free area, so add margin to the calculated flow and keep the filter accessible. If a site reaches 50–55 °C — a roof plant room, a kitchen or a west-facing wall — send the measured temperature and running hours. BAER confirms the motor configuration against that duty; no universal high-temperature claim is published for the whole catalogue.</p>
<figure><img src="/images/baer-hi-pot-test.webp" alt="Hi-pot electrical safety test at the BAER factory" width="960" height="720" loading="lazy"><figcaption>Routine electrical tests are run per production batch; ask for the report covering your model.</figcaption></figure>
<h2>SABER: Document Support, Not a Held Certificate</h2>
<p>Saudi shipments need importer-led SABER product conformity documentation. BAER supplies the technical file, test reports, product photos and factory information used in the importer's registration; BAER does not hold the SABER certificate and the importer's assessment body completes the process. State the exact model and voltage when requesting documents. The main export classification for KLT panel fans is HS 8414512000; confirm the final line with your customs broker for the shipped configuration.</p>
<p>BAER's own file covers CE, CB reports, CCC and ISO 9001. Certificates are issued for specific models, so request the set matching your order. The <a href="/saber-saso-exhaust-fan-certification">SABER / SASO guide</a> gives the full document chain, and the <a href="/exhaust-fan-certifications-guide">certifications guide</a> lists what each document covers. SAA is not held and is irrelevant to a Saudi shipment; it is not presented as a held certificate.</p>
<figure><img src="/images/baer-certificate-wall.webp" alt="Certificate wall at the BAER factory" width="960" height="720" loading="lazy"><figcaption>Certificate scope is checked against the exact model and voltage before documents are issued.</figcaption></figure>
<h2>Worked Example: A Villa Floor, Not a Generic Room</h2>
<p>A villa has three bathrooms of 2 m × 2 m × 2.5 m (10 m³ each) and a kitchen of 4 m × 3 m × 2.5 m (30 m³). At 8 air changes per hour each bathroom needs 80 m³/h; with about 15% for a short duct and grille the target is roughly 92 m³/h. KLT-10B at 150 m³/h covers each bathroom with margin. The kitchen at 10 changes needs 300 m³/h before duct allowance; KLT-12B at 380 m³/h fits a short run, while a long duct calls for a recalculation rather than a larger fan by default.</p>
<p>The specification sent to Shengzhou then reads: 220 V / 60 Hz, 160×160 mm bathroom cut-out, shutter type, target sound level at the room, 50 °C minimum motor duty, carton marking, and the Saudi document set. One hundred pieces per model is the order minimum. If the contractor lengthens the duct, recalculate the static pressure before changing the model — the <a href="/exhaust-fan-performance-curve-guide">performance curve guide</a> shows why the rated point is not the installed point.</p>
<h2>KLT Data Used in Saudi Selection</h2>
<p>These six panel fans share one motor family. The 6 to 18 inch labels describe the mounting format; compare airflow, cut-out and carton data, not the label.</p>
""" + MODEL_TABLE + """
<p class="note">MOQ is 100 pieces per model. Full specification: <a href="/klt-series-panel-exhaust-fan">KLT series page</a>. Net weight is confirmed on the order packing list, not printed in the catalogue.</p>
<figure><img src="/images/baer-panel-fan-klt-front.webp" alt="Front view of a KLT panel exhaust fan" width="960" height="720" loading="lazy"><figcaption>The cut-out is the wall opening, not the front plate dimension.</figcaption></figure>
<h2>Carton Planning for a Saudi Order</h2>
<p>Export packing is model-specific. The figures below are pieces, cubic metres and gross weight per export carton. They are useful for an early container estimate; the final packing list is issued with the order.</p>
""" + PACK_TABLE + """
<p class="note">A 100-piece KLT-10B order is 5 cartons; the same quantity of KLT-30B is 100 cartons. See the <a href="/exhaust-fan-container-loading-guide">container loading guide</a> for loading calculations.</p>
<figure><img src="/images/baer-cartons-on-pallets.webp" alt="BAER export cartons on pallets" width="960" height="720" loading="lazy"><figcaption>Packing differs sharply by model; plan the container from the real table.</figcaption></figure>
<h2>What BAER Does Not Claim</h2>
<div class="warn"><p>No published prices and no fixed sea transit time. No SABER certificate held by BAER. No SAA certification. No corrosion-resistant coating or marine package — BAER has no anti-corrosion or anti-humidity solution for these models; a coastal or humid site needs a maintenance plan and a separately specified fan. Every order is quoted by configuration.</p></div>
<h2>How a Saudi Product Order Moves</h2>
<ol>
<li>Send room data, mounting type, quantity and 220 V / 60 Hz supply using the <a href="/exhaust-fan-rfq-template">RFQ template</a>.</li>
<li>BAER confirms model, cut-out, motor duty, packing and the document scope for that model.</li>
<li>Sample approval against the agreed configuration; MOQ is 100 pieces per model.</li>
<li>Production and routine electrical testing, then export carton packing.</li>
<li>Document set issued for the named Saudi port and importer.</li>
</ol>
<h2>Frequently Asked Questions</h2>
""" + "\n".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in SA_FAQ) + """
<h2>Related Pages</h2>
<ul>
<li><a href="/ar/saudi-arabia-exhaust-fan-products">النسخة العربية / Arabic version of this product page</a></li>
<li><a href="/jeddah-exhaust-fan-supplier">Jeddah city page</a> — Western Province port and hotel projects.</li>
<li><a href="/saudi-arabia-exhaust-fan-supplier">Saudi Arabia supplier page</a> — market and logistics overview.</li>
<li><a href="/saber-saso-exhaust-fan-certification">SABER / SASO certification guide</a> — document chain.</li>
<li><a href="/resources">Resources hub</a> and the <a href="/exhaust-fan-rfq-template">RFQ template</a>.</li>
</ul>
<div class="cta"><h2 style="color:#fff;border:none;margin:0 0 10px">Send the room data, not just an inch size</h2><p style="color:#CBD5E1">Model, cut-out, 60 Hz supply, motor duty and quantity. We return the confirmed specification before quoting.</p><a href="/exhaust-fan-rfq-template">Get the RFQ template</a><a href="/contact/">Contact BAER</a></div>"""

SA_TITLE = "Saudi Arabia Exhaust Fan Products | 220V/60Hz | BAER"
SA_DESC = "Product-led guide to BAER exhaust fans for Saudi Arabia: 220V/60Hz KLT models, >=50C motor duty, SABER document support, hotel and villa selection. MOQ 100 pcs."
SA_HERO = "Product-led selection for Saudi projects: 220 V / 60 Hz supply, 45–50 °C ambient guidance, SABER document support and model data for hotels and villas."
SA_PROPS = [("Supply", "220 V / 60 Hz confirmed per order"), ("Motor duty", "rated at or above 50 °C for Middle East ambient"), ("MOQ", "100 pieces per model"), ("Export classification", "HS 8414512000"), ("Document support", "technical file for importer-led SABER registration")]

# ---------------------------------------------------------------- EN Iraq
IQ_FAQ = [
    ("Can these fans run on a 180–250 V supply?", "For Iraqi projects BAER recommends the 180–250 V operating band with thermal overload protection, rather than a single nominal voltage. State the measured grid range at RFQ stage so the motor build is confirmed for your site."),
    ("Are the fans dust-proof or corrosion-resistant?", "No blanket rating is published for the standard KLT range. Dust is handled by grille choice, accessible filters and a cleaning schedule; ask for the protection option of the exact model. BAER has no corrosion-resistant coating or marine package for these fans."),
    ("How do you specify for Basra heat and humidity?", "Use the same Gulf ambient guidance of 45–50 °C and a motor rated at least 50 °C. For coastal humidity, agree a maintenance plan and check the motor and grille specification per model. Do not treat a standard catalogue fan as a marine-duty product."),
    ("Which documents come with an Iraq order?", "BAER supplies CE, CB reports, CCC and ISO 9001 documents for the exact model and voltage, plus the commercial invoice and packing list. Confirm any additional importer requirement at RFQ stage; no certificate is claimed beyond the documents actually issued."),
    ("What is the order minimum and are prices published?", "MOQ is 100 pieces per model. Prices are quoted per configuration and are not published, and no fixed sea transit number is printed — carrier schedules and customs clearance vary by order."),
]

IQ_BODY = """<div class="lead">This page is the product counterpart to the <a href="/iraq-exhaust-fan-supplier">Iraq supplier page</a>. It turns a grid range, a dusty room and a repeated-room project into a BAER model list and a written specification. Use the supplier page for market and port logistics; use this page to pick the fan.</div>
<h2>Iraq Product Map by Application</h2>
<p>Iraqi enquiries usually start with the electrical supply, not the catalogue. Match the grid first, then the heat and dust load, then the cut-out. The table below is the starting map for the product families BAER supplies.</p>
""" + table(["Iraqi application", "BAER family", "Typical model", "Rated airflow", "Confirm before ordering"], [
    ("Classroom / office room", "KLT panel", "KLT-20B", "792 m³/h", "180–250 V band, cut-out, grille access"),
    ("Residential bathroom", "KLT panel", "KLT-10B / KLT-12B", "150 / 380 m³/h", "Voltage range, sound target, shutter type"),
    ("Small kitchen / utility", "KLT panel", "KLT-18B / KLT-25B", "432 / 1,500 m³/h", "Grease load, cleaning access, duct length"),
    ("Workshop / loading area", "FA axial", "FA family", "Per model", "Free-area mounting, not restrictive ducts"),
]) + """
<p class="note">Airflow sizing comes first: use the <a href="/exhaust-fan-airflow-calculation-guide">airflow calculation guide</a>, then check the <a href="/exhaust-fan-model-spec-quick-reference">model specification quick reference</a>.</p>
<figure><img src="/images/klt-series-lineup.webp" alt="KLT panel exhaust fans at the BAER factory" width="960" height="720" loading="lazy"><figcaption>Six KLT panel sizes cover the repeated-room layouts common in Iraqi projects.</figcaption></figure>
<h2>180–250 V Wide Voltage: The First Specification Line</h2>
<p>Iraq's grid fluctuates. For project orders BAER recommends the 180–250 V operating band with thermal overload protection instead of a single nominal voltage. That choice protects the motor through voltage swings and long cooling seasons. It is not a universal option: state the measured range at RFQ stage and BAER confirms the motor build for the exact model. The <a href="/iraq-exhaust-fan-supplier">Iraq supplier page</a> records the same recommendation at market level.</p>
<p>Put the voltage band, frequency, phase and protection requirement on the RFQ, the drawing and the purchase order. A fan ordered at a single nominal voltage for a site that regularly sees a much lower supply will not deliver the catalogue airflow, even when the model number is correct.</p>
<figure><img src="/images/panel-fan-assembly-line.webp" alt="Panel fans on the BAER assembly line" width="960" height="720" loading="lazy"><figcaption>Motor build is confirmed per order; MOQ is 100 pieces per model.</figcaption></figure>
<h2>Dust, Heat and Humidity: How to Specify Without Overclaiming</h2>
<p>BAER's <a href="/exhaust-fan-middle-east-climate">Middle East climate guidance</a> uses 45–50 °C ambient air and a motor rating of at least 50 °C. Fine dust loads a grille and reduces free area, so add margin in the calculation and keep the filter accessible for cleaning. In Basra, coastal humidity adds a maintenance requirement; agree the inspection interval with the building operator.</p>
<p>BAER does not publish a dust-proof rating for the standard KLT range and has no corrosion-resistant coating or marine package. If the project needs a special protection level, ask for the exact model's protection option and treat it as a separate specification — do not read this page as a marine-duty claim.</p>
<h2>Worked Example: A Basra Classroom Block</h2>
<p>Take twelve classrooms, each 7 m × 6 m × 3 m = 126 m³. At 6 air changes per hour the target is 756 m³/h per room. Allow about 15% for grille and short-duct resistance and the design target is roughly 870 m³/h. KLT-20B at 792 m³/h sits under that target; KLT-25B at 1,500 m³/h has margin but a larger cut-out. The right answer is to check the actual duct and grille with the <a href="/exhaust-fan-airflow-calculation-guide">airflow method</a> before choosing — a repeated-room layout is where a small model difference multiplies across an entire order.</p>
<p>The specification sent to the factory states: 180–250 V band with thermal overload, 50 Hz, the confirmed cut-out, grille type, target airflow per room, cleaning access, carton marking and the document set. MOQ is 100 pieces per model. The <a href="/exhaust-fan-performance-curve-guide">performance curve guide</a> explains why installed airflow is lower than the rated point once resistance is added.</p>
<h2>KLT Data Used in Iraq Selection</h2>
<p>The six panel models share a motor family. Compare airflow in m³/h and the wall cut-out — the inch label is only the mounting format.</p>
""" + MODEL_TABLE + """
<p class="note">MOQ is 100 pieces per model. Full data: <a href="/klt-series-panel-exhaust-fan">KLT series page</a>. Net weight is confirmed on the order packing list.</p>
<figure><img src="/images/baer-green-shutter-panel-fan.webp" alt="Green shutter panel exhaust fan" width="960" height="720" loading="lazy"><figcaption>Shutter selection affects the free area available to the fan.</figcaption></figure>
<h2>Carton Planning for an Iraq Order</h2>
<p>Packing is per export carton and differs by model. These are the published pieces, cubic metres and gross weight values; the final packing list is issued with the order.</p>
""" + PACK_TABLE + """
<p class="note">A 100-piece KLT-10B order is 5 cartons; KLT-30B at the same quantity is 100 cartons. Details: <a href="/exhaust-fan-container-loading-guide">container loading guide</a>.</p>
<figure><img src="/images/baer-export-cartons-warehouse.webp" alt="Export cartons in the BAER warehouse" width="960" height="720" loading="lazy"><figcaption>Carton counts drive freight planning more than the fan's physical size.</figcaption></figure>
<h2>Documents and Order Path</h2>
<p>BAER supplies CE, CB reports, CCC and ISO 9001 documents for the exact model and voltage, with the commercial invoice and packing list. Ask for the certificate scope by model, not by catalogue. The <a href="/exhaust-fan-certifications-guide">certifications guide</a> and the <a href="/resources">resources hub</a> explain the document set; the <a href="/exhaust-fan-rfq-template">RFQ template</a> collects the fields BAER needs.</p>
<ol>
<li>Send room data, measured voltage range, mounting type and quantity.</li>
<li>BAER confirms motor build, cut-out, packing and document scope.</li>
<li>Approve the sample configuration; MOQ is 100 pieces per model.</li>
<li>Production and routine testing, then export packing.</li>
<li>Documents issued for the named port of discharge and consignee.</li>
</ol>
<h2>What BAER Does Not Claim</h2>
<div class="warn"><p>No published prices and no fixed sea transit time. No SAA certification. No corrosion-resistant coating or marine package. No blanket dust-proof or IP rating for the standard KLT range. Everything is confirmed against the named model at RFQ stage.</p></div>
<h2>Frequently Asked Questions</h2>
""" + "\n".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in IQ_FAQ) + """
<h2>Related Pages</h2>
<ul>
<li><a href="/ar/iraq-exhaust-fan-products">النسخة العربية / Arabic version of this product page</a></li>
<li><a href="/iraq-exhaust-fan-supplier">Iraq supplier page</a> — market, grid and port overview.</li>
<li><a href="/middle-east-exhaust-fan-supplier">Middle East supplier hub</a> — country comparison.</li>
<li><a href="/exhaust-fan-certifications-guide">Certifications guide</a> and <a href="/resources">resources hub</a>.</li>
<li><a href="/exhaust-fan-rfq-template">RFQ template</a> — send the complete specification in one round.</li>
</ul>
<div class="cta"><h2 style="color:#fff;border:none;margin:0 0 10px">Send the voltage range and the room data</h2><p style="color:#CBD5E1">BAER confirms the motor build, model, cut-out and documents before quoting.</p><a href="/exhaust-fan-rfq-template">Get the RFQ template</a><a href="/contact/">Contact BAER</a></div>"""

IQ_TITLE = "Iraq Exhaust Fan Products | 180-250V Models | BAER"
IQ_DESC = "Product-led guide to BAER exhaust fans for Iraq: 180-250V motors, dust and heat specification, Basra classroom example, carton packing. MOQ 100 pcs."
IQ_HERO = "Product-led selection for Iraqi projects: 180–250 V wide-voltage motors, dust and heat specification, and model data for Basra and other cities."
IQ_PROPS = [("Supply", "180–250 V band with thermal overload protection, confirmed per order"), ("Climate", "45–50 °C ambient guidance; motor rated at least 50 °C"), ("MOQ", "100 pieces per model"), ("Export classification", "HS 8414512000"), ("Documentation", "CE, CB report, CCC, ISO 9001 for the exact model")]

# ---------------------------------------------------------------- AR Saudi
SA_AR_FAQ = [
    ("هل الطرازات السعودية تعمل على 220 فولت/60 هرتز؟", "نعم، تُحدد طلبات المملكة في مرحلة عرض السعر على 220 فولت/60 هرتز. الكتالوج القياسي لـ KLT هو 220 فولت/50 هرتز، ويُأكد إصدار 60 هرتز حسب الطلب. لا تفترض أن بيانات 50 هرتز تنطبق دون تأكيد."),
    ("ما مستندات سابر التي توفرها باير؟", "تُعدّ باير الملف الفني وتقارير الاختبار وصور الطراز ومعلومات المصنع التي يحتاجها المستورد لتسجيل سابر. باير ليست حاملة الشهادة؛ إذ يكمل المستورد وجهة التقييم التسجيل. تُقدَّم مستندات CE وCCC وISO 9001 وتقارير CB للطراز والجهد المحددين."),
    ("ما موتور المناسب لموقع تصل حرارته إلى 50–55 درجة؟", "توصي إرشادات باير للشرق الأوسط بموتور مُصنّف 50 درجة فأعلى عند حرارة محيطة 45–50 درجة. إذا وصلت الحرارة المقيسة إلى 50–55 درجة، أرسل الرقم وساعات التشغيل؛ فتؤكد باير تهيئة الموتور قبل عرض السعر. لا يوجد تصنيف حراري عام لكل الطرازات."),
]
SA_AR_BODY = """<div class="lead">هذه صفحة المنتجات، لا نظرة عامة على السوق. راجع <a href="../saudi-arabia-exhaust-fan-supplier">صفحة المورد في السعودية</a> لظروف السوق، وهنا تُربط غرفة الفندق أو الفيلا بطراز باير ومواصفة مكتوبة. جميع الأرقام قيم الكتالوج ويُأكد التهيئة عند запрос عرض السعر.</div>
<h2>خريطة اختيار منتجات باير في السعودية</h2>
<p>ابدأ بحجم الغرفة ومعدل تبديل الهواء، ثم حدد التردد ومقاس الفتحة. الجدول نقطة البداية وليس بديلاً عن حساب التهوية.</p>
""" + table(["التطبيق", "العائلة", "الطراز", "التدفق", "ما يُؤكَّد"], [
    ("حمام ضيوف في فندق", "KLT لوحي", "KLT-10B / 12B", "150 / 380 م³/س", "الفتحة، الصوت، 60 هرتز"),
    ("حمام أو غرفة خدمات في فيلا", "KLT لوحي", "KLT-18B / 20B", "432 / 792 م³/س", "طول القناة، مساحة الشبك"),
    ("مطبخ فيلا / مطعم صغير", "KLT أو FA محوري", "KLT-25B / 30B", "1,500 / 1,800 م³/س", "الدهون، سهولة التنظيف"),
]) + """
<p class="note">احسب التهوية أولاً عبر <a href="../exhaust-fan-airflow-calculation-guide">دليل حساب التهوية</a>، ثم قارن <a href="../exhaust-fan-model-spec-quick-reference">مرجع المواصفات</a>. مقاس البوصة هو مقاس التركيب وليس قيمة التدفق.</p>
<figure><img src="/images/klt-series-lineup.webp" alt="مراوح KLT اللوحية في مصنع باير" width="960" height="720" loading="lazy"><figcaption>ستة مقاسات لوحية تغطي غرف الفنادق والفلل السعودية.</figcaption></figure>
<h2>المواصفة الكهربائية: 60 هرتز أولاً</h2>
<p>السعودية هي سوق الـ 60 هرتز في الخليج. الكتالوج القياسي لـ KLT هو 220 فولت/50 هرتز، وتُحدد طلبات المملكة 220 فولت/60 هرتز مع تأكيد توفر الموتور وبيانات الاختبار لكل طلب. قد تتغير السرعة والتدفق والضجيج مع التردد، لذا لا تنقل بيانات 50 هرتز دون تأكيد. اكتب التردد في طلب العرض والرسم وأمر الشراء.</p>
<h2>الحرارة والغبار</h2>
<p>تعتمد إرشادات <a href="../exhaust-fan-middle-east-climate">مناخ الشرق الأوسط</a> في باير حرارة محيطة 45–50 درجة وموتورًا مُصنّفًا 50 درجة فأعلى. الغبار يقلل مساحة الشبك الفعالة، لذا أضف هامشًا للحساب واجعل الفلتر قابلًا للتنظيف. إذا بلغت حرارة الموقع 50–55 درجة أرسل القيمة وساعات التشغيل لتأكيد التهيئة. لا توجد مواصفة مقاومة للتآكل أو حزمة بحرية لهذه الطرازات.</p>
<figure><img src="/images/baer-hi-pot-test.webp" alt="اختبار السلامة الكهربائية في مصنع باير" width="960" height="720" loading="lazy"><figcaption>تُجرى اختبارات كهربائية لكل دفة إنتاج.</figcaption></figure>
<h2>سابر: دعم مستندات لا شهادة حائزة</h2>
<p>تُعدّ باير الملف الفني وتقارير الاختبار وصور الطراز ومعلومات المصنع اللازمة لتسجيل المستورد في سابر، وهي ليست حاملة الشهادة. رمز HS الرئيسي لمراوح KLT اللوحية هو 8414512000 مع وجوب التأكيد مع مخلصك الجمركي. مستندات CE وCCC وISO 9001 وتقارير CB تُقدَّم للطراز والجهد المحددين. راجع <a href="../saber-saso-exhaust-fan-certification">دليل سابر/SASO</a> و<a href="../exhaust-fan-certifications-guide">دليل الشهادات</a>.</p>
<h2>مثال عملي: غرف خدمة فيلا</h2>
<p>ثلاثة حمامات بمساحة 2 × 2 × 2.5 م (10 م³ لكل منها) عند 8 تبديلات/ساعة تحتاج 80 م³/س للغرفة؛ مع هامش 15% تصبح نحو 92 م³/س، فيغطي KLT-10B البالغ 150 م³/س الطلب. المطبخ 4 × 3 × 2.5 م (30 م³) عند 10 تبديلات يحتاج 300 م³/س قبل هامش القناة؛ KLT-12B البالغ 380 م³/س مناسب للقناة القصيرة، وإلا أعد الحساب. المواصفة ترسل بـ 220 فولت/60 هرتز، مقاس فتحة 160×160 مم، نوع المصراع، موتور 50 درجة فأعلى، و100 قطعة كحد أدنى لكل طراز.</p>
<h2>بيانات الطرازات والتغليف</h2>
""" + MODEL_TABLE + """
<p class="note">الحد الأدنى للطلب 100 قطعة لكل طراز. بيانات التغليف الكاملة في <a href="../exhaust-fan-container-loading-guide">دليل تحميل الحاويات</a>.</p>
""" + PACK_TABLE + """
<h2>ما لا تدّعيه باير</h2>
<div class="warn"><p>لا أسعار منشورة، ولا مدة شحن بحري ثابتة، ولا شهادة SAA، ولا طلاء مقاوم للتآكل أو حزمة بحرية، ولا شهادة سابر حائزة. كل مواصفة تُأكد للطراز المحدد في طلب العرض.</p></div>
<h2>الأسئلة الشائعة</h2>
""" + "\n".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in SA_AR_FAQ) + """
<h2>صفحات ذات صلة</h2>
<ul>
<li><a href="../saudi-arabia-exhaust-fan-products">English product page</a></li>
<li><a href="../jeddah-exhaust-fan-supplier">صفحة جدة</a> · <a href="../saudi-arabia-exhaust-fan-supplier">صفحة المورد السعودية</a></li>
<li><a href="../middle-east-exhaust-fan-supplier">مركز الشرق الأوسط</a> · <a href="../exhaust-fan-rfq-template">نموذج طلب العرض</a> · <a href="../resources">مركز المصادر</a></li>
</ul>
<div class="cta"><h2 style="color:#fff;border:none;margin:0 0 10px">أرسل مواصفة الغرفة والتردد</h2><p style="color:#CBD5E1">نؤكد الطراز والفتحة والمستندات قبل عرض السعر.</p><a href="../exhaust-fan-rfq-template">نموذج طلب العرض</a><a href="../contact/">اتصل بباير</a></div>"""

SA_AR_TITLE = "منتجات مراوح العادم للسعودية | 220 فولت 60 هرتز | باير"
SA_AR_DESC = "صفحة منتجات مراوح باير للسعودية: طرازات KLT بتردد 60 هرتز، موتور 50 درجة فأعلى، دعم مستندات سابر، واختيار للفنادق والفلل. الحد الأدنى 100 قطعة."
SA_AR_H1 = "منتجات مراوح العادم للسعودية"
SA_AR_HERO = "اختيار المنتج للمشاريع السعودية: 220 فولت/60 هرتز، إرشادات حرارة 45–50 درجة، دعم مستندات سابر، وبيانات طرازات الفنادق والفلل."
SA_AR_PROPS = [("التردد", "220 فولت/60 هرتز يُأكد حسب الطلب"), ("الموتور", "مُصنّف 50 درجة فأعلى"), ("الحد الأدنى", "100 قطعة لكل طراز"), ("رمز HS", "8414512000")]

# ---------------------------------------------------------------- AR Iraq
IQ_AR_FAQ = [
    ("هل تعمل المراوح على نطاق 180–250 فولت؟", "نعم، نوصي للمشاريع العراقية بنطاق تشغيل 180–250 فولت مع حماية حرارية بدلاً من جهد اسمي واحد. أرسل النطاق المقاس في طلب العرض لتأكيد تهيئة الموتور للطراز المحدد."),
    ("هل المراوح مقاومة للغبار أو للتآكل؟", "لا توجد مواصفة عامة معلنة لطرازات KLT القياسية. يُعالج الغبار باختيار الشبك والفلاتر القابلة للتنظيف وبرنامج صيانة. لا تتوفر لدى باير طلاءات مقاومة للتآكل أو حزمة بحرية لهذه الطرازات."),
    ("كيف تُحدد المواصفة لحرارة ورطوبة البصرة؟", "استخدم إرشادات الخليج ذاتها: حرارة محيطة 45–50 درجة وموتور 50 درجة فأعلى. في المناطق الساحلية اتفق على خطة صيانة، ولا تعتبر المروحة القياسية منتجًا بحريًا."),
]
IQ_AR_BODY = """<div class="lead">هذه صفحة المنتجات الخاصة بالعراق، مكملة لـ <a href="../iraq-exhaust-fan-supplier">صفحة المورد العراقية</a>. تحوّل نطاق الجهد والغبار وحرارة الموقع إلى قائمة طرازات ومواصفة مكتوبة.</div>
<h2>خريطة منتجات باير في العراق</h2>
<p>ابدأ بالشبكة الكهربائية، ثم حرارة الموقع والغبار، ثم مقاس الفتحة.</p>
""" + table(["التطبيق", "العائلة", "الطراز", "التدفق", "ما يُؤكَّد"], [
    ("قاعة دراسية / مكتب", "KLT لوحي", "KLT-20B", "792 م³/س", "نطاق 180–250 فولت، الفتحة، الشبك"),
    ("حمام سكني", "KLT لوحي", "KLT-10B / 12B", "150 / 380 م³/س", "الجهد، الصوت، نوع المصراع"),
    ("مطبخ صغير / ورشة", "KLT أو FA", "KLT-18B / 25B", "432 / 1,500 م³/س", "الدهون، طول القناة"),
]) + """
<p class="note">احسب التهوية عبر <a href="../exhaust-fan-airflow-calculation-guide">دليل الحساب</a> ثم راجع <a href="../exhaust-fan-model-spec-quick-reference">مرجع الطرازات</a>.</p>
<figure><img src="/images/klt-series-lineup.webp" alt="مراوح KLT في مصنع باير" width="960" height="720" loading="lazy"><figcaption>ستة مقاسات تغطي المشاريع السكنية والتعليمية العراقية.</figcaption></figure>
<h2>180–250 فولت: أول سطر في المواصفة</h2>
<p>توصي باير للمشاريع العراقية بنطاق 180–250 فولت مع حماية حرارية ضد تذبذب الشبكة. يُحدد النطاق المقاس في طلب العرض ويُؤكد تهيئة الموتور لكل طراز. اكتب النطاق والتردد وشرط الحماية في الطلب والرسم وأمر الشراء.</p>
<h2>الغبار والحرارة والرطوبة</h2>
<p>تعتمد إرشادات <a href="../exhaust-fan-middle-east-climate">مناخ الشرق الأوسط</a> حرارة 45–50 درجة وموتورًا 50 درجة فأعلى. الغبار يقلل مساحة الشبك، لذا أضف هامشًا واجعل التنظيف ممكنًا. في البصرة تضيف الرطوبة الساحلية متطلبات صيانة. لا تدّعي باير طلاءً مقاومًا للتآكل أو حزمة بحرية لهذه الطرازات.</p>
<figure><img src="/images/panel-fan-assembly-line.webp" alt="خط تجميع المراوح اللوحية" width="960" height="720" loading="lazy"><figcaption>تهيئة الموتور تُؤكد لكل طلب؛ الحد الأدنى 100 قطعة للطراز.</figcaption></figure>
<h2>مثال: مجمع مدارس في البصرة</h2>
<p>اثنا عشر فصلًا دراسيًا بمساحة 7 × 6 × 3 م = 126 م³ لكل منها. عند 6 تبديلات/ساعة يحتاج الفصل 756 م³/س؛ مع هامش 15% يصبح الهدف نحو 870 م³/س. KLT-20B عند 792 م³/س أقل من الهدف، وKLT-25B عند 1,500 م³/س أكبر بمقاس فتحة مختلف. الحساب الفعلي للقناة والشبك يحدد الاختيار. المواصفة تُرسل بـ 180–250 فولت، 50 هرتز، حماية حرارية، ونوع الشبك، وبحد أدنى 100 قطعة للطراز.</p>
<h2>بيانات الطرازات والتغليف</h2>
""" + MODEL_TABLE + """
<p class="note">الحد الأدنى 100 قطعة لكل طراز. التغليف الكامل في <a href="../exhaust-fan-container-loading-guide">دليل تحميل الحاويات</a>.</p>
""" + PACK_TABLE + """
<h2>المستندات وخطوات الطلب</h2>
<p>تُقدَّم مستندات CE وCCC وISO 9001 وتقارير CB للطراز والجهد المحددين مع الفاتورة وقائمة التعبئة. راجع <a href="../exhaust-fan-certifications-guide">دليل الشهادات</a> و<a href="../exhaust-fan-rfq-template">نموذج طلب العرض</a> و<a href="../resources">مركز المصادر</a>. الخطوات: إرسال بيانات الغرفة ونطاق الجهد → تأكيد الموتور والفتحة والمستندات → اعتماد العينة → الإنتاج والاختبار → إصدار المستندات لميناء الوصول.</p>
<h2>ما لا تدّعيه باير</h2>
<div class="warn"><p>لا أسعار منشورة، ولا مدة شحن ثابتة، ولا شهادة SAA، ولا طلاء مقاوم للتآكل أو حزمة بحرية، ولا تصنيف عام مقاوم للغبار لطرازات KLT القياسية.</p></div>
<h2>الأسئلة الشائعة</h2>
""" + "\n".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in IQ_AR_FAQ) + """
<h2>صفحات ذات صلة</h2>
<ul>
<li><a href="../iraq-exhaust-fan-products">English product page</a></li>
<li><a href="../iraq-exhaust-fan-supplier">صفحة المورد العراقية</a> · <a href="../middle-east-exhaust-fan-supplier">مركز الشرق الأوسط</a></li>
<li><a href="../exhaust-fan-rfq-template">نموذج طلب العرض</a> · <a href="../resources">مركز المصادر</a></li>
</ul>
<div class="cta"><h2 style="color:#fff;border:none;margin:0 0 10px">أرسل نطاق الجهد وبيانات الغرفة</h2><p style="color:#CBD5E1">نؤكد الموتور والطراز والمستندات قبل عرض السعر.</p><a href="../exhaust-fan-rfq-template">نموذج طلب العرض</a><a href="../contact/">اتصل بباير</a></div>"""

IQ_AR_TITLE = "منتجات مراوح العادم للعراق | 180–250 فولت | باير"
IQ_AR_DESC = "صفحة منتجات مراوح باير للعراق: موتورات 180–250 فولت، مواصفات الغبار والحرارة، مثال لمشروع في البصرة، وبيانات التغليف. الحد الأدنى 100 قطعة."
IQ_AR_H1 = "منتجات مراوح العادم للعراق"
IQ_AR_HERO = "اختيار المنتج للمشاريع العراقية: نطاق 180–250 فولت، مواصفات الغبار والحرارة، وبيانات طرازات مشاريع البصرة والمدن الأخرى."
IQ_AR_PROPS = [("الجهد", "180–250 فولت مع حماية حرارية، يُأكد حسب الطلب"), ("الحرارة", "موتور 50 درجة فأعلى"), ("الحد الأدنى", "100 قطعة لكل طراز"), ("رمز HS", "8414512000")]

PAGES = [
    (SA_EN, "en", SA_TITLE, SA_DESC, "Exhaust Fan Products for Saudi Arabia", SA_HERO, SA_BODY, CSS_EN, HEADER_EN, FOOTER_EN, "BAER KLT Panel Exhaust Fans for Saudi Projects", "KLT-SA-60HZ", SA_PROPS, SA_FAQ),
    (IQ_EN, "en", IQ_TITLE, IQ_DESC, "Exhaust Fan Products for Iraq", IQ_HERO, IQ_BODY, CSS_EN, HEADER_EN, FOOTER_EN, "BAER KLT Panel Exhaust Fans for Iraq Projects", "KLT-IQ-180250", IQ_PROPS, IQ_FAQ),
    (SA_AR, "ar", SA_AR_TITLE, SA_AR_DESC, SA_AR_H1, SA_AR_HERO, SA_AR_BODY, CSS_AR, HEADER_AR, FOOTER_AR, "مراوح KLT اللوحية للمشاريع السعودية", "KLT-SA-60HZ", SA_AR_PROPS, SA_AR_FAQ),
    (IQ_AR, "ar", IQ_AR_TITLE, IQ_AR_DESC, IQ_AR_H1, IQ_AR_HERO, IQ_AR_BODY, CSS_AR, HEADER_AR, FOOTER_AR, "مراوح KLT اللوحية للمشاريع العراقية", "KLT-IQ-180250", IQ_AR_PROPS, IQ_AR_FAQ),
]

# ---------------------------------------------------------------- patches
PATCHES = [
    ("middle-east-exhaust-fan-supplier.html",
     '<a href="/saudi-arabia-exhaust-fan-supplier">View Saudi Arabia page →</a>',
     '<a href="/saudi-arabia-exhaust-fan-supplier">View Saudi Arabia page →</a>\n      <a href="/saudi-arabia-exhaust-fan-products" style="color:#C0392B;font-weight:700;">Saudi product page →</a>',
     "ME hub Saudi card",
     "Saudi product page →"),
    ("middle-east-exhaust-fan-supplier.html",
     '<a href="/iraq-exhaust-fan-supplier">View Iraq page →</a>',
     '<a href="/iraq-exhaust-fan-supplier">View Iraq page →</a>\n      <a href="/iraq-exhaust-fan-products" style="color:#C0392B;font-weight:700;">Iraq product page →</a>',
     "ME hub Iraq card",
     "Iraq product page →"),
    ("middle-east-exhaust-fan-supplier.html",
     '<li><a href="/saudi-arabia-exhaust-fan-supplier" style="color:#C0392B;font-weight:700;text-decoration:none;">Saudi Arabia &mdash; 60Hz-rated fans for Saudi heat</a></li>',
     '<li><a href="/saudi-arabia-exhaust-fan-supplier" style="color:#C0392B;font-weight:700;text-decoration:none;">Saudi Arabia &mdash; 60Hz-rated fans for Saudi heat</a></li>\n  <li><a href="/saudi-arabia-exhaust-fan-products" style="color:#C0392B;font-weight:700;text-decoration:none;">Saudi Arabia products &mdash; 60Hz / heat / SABER files</a></li>',
     "ME hub selection path Saudi",
     "Saudi Arabia products &mdash;"),
    ("middle-east-exhaust-fan-supplier.html",
     '<li><a href="/iraq-exhaust-fan-supplier" style="color:#C0392B;font-weight:700;text-decoration:none;">Iraq &mdash; grid conditions, wide-voltage motors, dust-resistant designs</a></li>',
     '<li><a href="/iraq-exhaust-fan-supplier" style="color:#C0392B;font-weight:700;text-decoration:none;">Iraq &mdash; grid conditions, wide-voltage motors, dust-resistant designs</a></li>\n  <li><a href="/iraq-exhaust-fan-products" style="color:#C0392B;font-weight:700;text-decoration:none;">Iraq products &mdash; 180&ndash;250V motor range and packing data</a></li>',
     "ME hub selection path Iraq",
     "Iraq products &mdash;"),
    ("resources.html",
     '<article class="card"><span class="tag">Middle East</span><h2>Saudi Arabia Exhaust Fan Supplier</h2>',
     '<article class="card"><span class="tag">Country Product Page</span><h2>Saudi Arabia Exhaust Fan Products</h2><p>220V/60Hz KLT models, >=50C motor duty, SABER document support and hotel / villa selection data.</p><a href="/saudi-arabia-exhaust-fan-products">View Saudi product page →</a></article>\n<article class="card"><span class="tag">Country Product Page</span><h2>Iraq Exhaust Fan Products</h2><p>180&ndash;250V wide-voltage models, dust and heat specification, Basra worked example and carton data.</p><a href="/iraq-exhaust-fan-products">View Iraq product page →</a></article>\n<article class="card"><span class="tag">Middle East</span><h2>Saudi Arabia Exhaust Fan Supplier</h2>',
     "resources two cards",
     "Country Product Page"),
    ("saber-saso-exhaust-fan-certification.html",
     'See also our <a href="/saudi-arabia-exhaust-fan-supplier" style="color:#C0392B;font-weight:700;">Saudi Arabia supply page</a> for product recommendations by application,',
     'See also our <a href="/saudi-arabia-exhaust-fan-products" style="color:#C0392B;font-weight:700;">Saudi Arabia product page</a> for model-level 220V/60Hz selection, and our <a href="/saudi-arabia-exhaust-fan-supplier" style="color:#C0392B;font-weight:700;">Saudi Arabia supply page</a> for product recommendations by application,',
     "SABER guide outbound link",
     "Saudi Arabia product page"),
    ("ar/saudi-arabia-exhaust-fan-supplier.html",
     '<div class="mkt-card"><h3>نظرة عامة على الخليج</h3>',
     '<div class="mkt-card"><h3>صفحة المنتجات السعودية (جديدة)</h3><p>طرازات KLT بتردد 60 هرتز، موتور 50 درجة فأعلى، ودعم مستندات سابر — اختيار المنتج للفنادق والفلل.</p><a href="saudi-arabia-exhaust-fan-products">افتح صفحة المنتجات ←</a></div>\n    <div class="mkt-card"><h3>نظرة عامة على الخليج</h3>',
     "AR Saudi card",
     "صفحة المنتجات السعودية (جديدة)"),
    ("ar/iraq-exhaust-fan-supplier.html",
     '<div class="mkt-card"><h3>الإمارات</h3>',
     '<div class="mkt-card"><h3>صفحة المنتجات العراقية (جديدة)</h3><p>موتورات 180–250 فولت، مواصفات الغبار والحرارة، وبيانات التغليف لمشاريع البصرة.</p><a href="iraq-exhaust-fan-products">افتح صفحة المنتجات ←</a></div>\n    <div class="mkt-card"><h3>الإمارات</h3>',
     "AR Iraq card",
     "صفحة المنتجات العراقية (جديدة)"),
]

REDIRECT_LINES = [
    "/saudi-arabia-exhaust-fan-products.html                  /saudi-arabia-exhaust-fan-products  301",
    "/iraq-exhaust-fan-products.html                          /iraq-exhaust-fan-products  301",
    "/ar/saudi-arabia-exhaust-fan-products.html               /ar/saudi-arabia-exhaust-fan-products  301",
    "/ar/iraq-exhaust-fan-products.html                       /ar/iraq-exhaust-fan-products  301",
]

LLMS_LINES = [
    "",
    "## Country product pages (2026-12)",
    "",
    "- [Saudi Arabia Exhaust Fan Products](https://baer-ventilation.com/saudi-arabia-exhaust-fan-products): 220V/60Hz KLT models, >=50C motor duty, SABER document support, hotel and villa selection.",
    "- [Iraq Exhaust Fan Products](https://baer-ventilation.com/iraq-exhaust-fan-products): 180-250V motors, dust and heat specification, Basra worked example, carton data.",
    "- [المنتجات السعودية (Arabic)](https://baer-ventilation.com/ar/saudi-arabia-exhaust-fan-products) · [المنتجات العراقية (Arabic)](https://baer-ventilation.com/ar/iraq-exhaust-fan-products)",
]

SITEMAP_UPDATED = ["saudi-arabia-exhaust-fan-supplier", "iraq-exhaust-fan-supplier", "middle-east-exhaust-fan-supplier", "resources", "saber-saso-exhaust-fan-certification", "ar/saudi-arabia-exhaust-fan-supplier", "ar/iraq-exhaust-fan-supplier"]
SITEMAP_NEW = [SA_EN, IQ_EN, SA_AR, IQ_AR]


def patch_sitemap(rel="sitemap.xml"):
    s = read(rel)
    added, touched = [], []
    for slug in SITEMAP_NEW:
        url = BASE + "/" + slug
        if "<loc>%s</loc>" % url in s:
            continue
        pr = "0.7" if slug.startswith("ar/") else "0.8"
        block = "  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>\n" % (url, DATE, pr)
        assert "</urlset>" in s
        s = s.replace("</urlset>", block + "</urlset>")
        added.append(url)
    for slug in SITEMAP_UPDATED:
        url = BASE + "/" + slug
        pat = re.compile(r"(<loc>" + re.escape(url) + r"</loc>\s*<lastmod>)([^<]+)(</lastmod>)")
        m = pat.search(s)
        if not m:
            raise SystemExit("sitemap: missing block for " + url)
        if m.group(2) != DATE:
            s = pat.sub(lambda mm: mm.group(1) + DATE + mm.group(3), s, count=1)
            touched.append(url)
    return s, added, touched


def append_lines(rel, lines):
    s = read(rel)
    todo = [ln for ln in lines if ln.strip() and ln not in s]
    if not todo:
        return s, []
    if not s.endswith("\n"):
        s += "\n"
    return s + "\n".join(todo) + "\n", todo


def main():
    actions = []
    for slug, lang, title, desc, h1, hero, body, css, header, footer, pname, sku, props, faqs in PAGES:
        if not (130 <= len(desc) <= 165):
            raise SystemExit("desc length out of range for %s: %d" % (slug, len(desc)))
        if len(title) > 65:
            raise SystemExit("title too long for %s: %d" % (slug, len(title)))
        actions.append(("NEW", slug + ".html", "title=%d desc=%d" % (len(title), len(desc))))
    for rel, old, new, label, marker in PATCHES:
        s = read(rel)
        cnt = s.count(old)
        if marker in s:
            actions.append(("SKIP", rel, label + " (already present)"))
        elif cnt != 1:
            raise SystemExit("patch anchor count %d for %s" % (cnt, label))
        else:
            actions.append(("PATCH", rel, label + " — anchor sample: " + old[:88]))
    sitemap, added, touched = patch_sitemap()
    actions.append(("SITEMAP", "sitemap.xml", "new=%d lastmod=%d" % (len(added), len(touched))))
    _, radd = append_lines("_redirects", REDIRECT_LINES)
    actions.append(("APPEND", "_redirects", "new=%d" % len(radd)))
    llms, ladd = append_lines("llms.txt", LLMS_LINES)
    actions.append(("APPEND", "llms.txt", "new=%d" % len(ladd)))

    print("DRY RUN" if DRY else "APPLY")
    for kind, where, info in actions:
        print("  %-8s %-52s %s" % (kind, where, info))
    if DRY:
        return
    for slug, lang, title, desc, h1, hero, body, css, header, footer, pname, sku, props, faqs in PAGES:
        f = slug + ".html"
        if os.path.isfile(path(f)):
            continue
        write(f, render(slug, lang, title, desc, h1, hero, body, css, header, footer, pname, sku, props, faqs))
        print("written", f)
    for rel, old, new, label, marker in PATCHES:
        s = read(rel)
        if marker in s:
            continue
        assert s.count(old) == 1, label
        write(rel, s.replace(old, new, 1))
        print("patched", rel, "-", label)
    write("sitemap.xml", sitemap)
    _, radd = append_lines("_redirects", REDIRECT_LINES)
    if radd:
        s = read("_redirects")
        write("_redirects", append_lines("_redirects", REDIRECT_LINES)[0])
    write("llms.txt", llms)
    print("done")


if __name__ == "__main__":
    main()
