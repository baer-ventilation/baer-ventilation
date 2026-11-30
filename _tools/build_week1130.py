# -*- coding: utf-8 -*-
"""Build the 11-30 optimization batch.

Scope:
  1. title/description rewrites for /resources and /exhaust-fans (P0-2)
  2. three new pages: Jeddah city, KDK equivalent, ATEX verification
  3. two page expansions: noise guide (+3 figures), airflow guide (+6 figures)
  4. sitemap / llms.txt / resources.html / Saudi page inbound links

Reads header/footer from the live Saudi page template. Idempotent: every write is
guarded by a URL/section marker; a second run changes nothing.
Usage: python _tools/build_week1130.py [--apply]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
DATE = "2026-11-30"
changes = []


def rd(name):
    return open(os.path.join(ROOT, name), "rb").read().decode("utf-8")


def crlf(s):
    return s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")


def wr(name, s):
    open(os.path.join(ROOT, name), "wb").write(crlf(s))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def add(act, name, note):
    changes.append((act, name, note))


# ---------------------------------------------------------------- shared shell
source = rd("saudi-arabia-exhaust-fan-supplier.html")
HEADER = re.search(r"<header class=\"site-header\">.*?</header>", source, re.S).group(0)
FOOTER = re.search(r"<footer style=\"background:#0f1f3d.*?</footer>", source, re.S).group(0)

CSS = """<style>
  .hero{background:linear-gradient(135deg,#0f1f3d 0%,#1a3a6b 100%);color:#fff;padding:70px 20px 55px;text-align:center}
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
  a{color:#1a3a6b}
</style>"""


def fig(src, alt, cap):
    return ('<figure><img src="/images/%s" alt="%s" width="960" height="720" loading="lazy">'
            '<figcaption>%s</figcaption></figure>' % (src, esc(alt), esc(cap)))


def faq_block(faqs):
    return "\n".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in faqs
    )


def page(title, desc, url, h1, lead, body, faqs, crumb):
    web = json.dumps({
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title, "description": desc, "url": url,
        "about": {"@type": "Organization", "@id": "https://baer-ventilation.com/#organization",
                  "name": "BAER Ventilation",
                  "legalName": "Zhejiang Baer Electrical Technology Co.,ltd",
                  "url": "https://baer-ventilation.com/"},
        "inLanguage": "en", "dateModified": DATE}, ensure_ascii=False)
    bc = json.dumps({
        "@context": "https://schema.org", "@type": "BreadcrumbList", "@id": url + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://baer-ventilation.com/"},
            {"@type": "ListItem", "position": 2, "name": "Resources", "item": "https://baer-ventilation.com/resources"},
            {"@type": "ListItem", "position": 3, "name": crumb, "item": url}]}, ensure_ascii=False)
    fq = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
        ensure_ascii=False)
    head = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-0Y7GNF2D0H"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-0Y7GNF2D0H');</script>
<title>__T__</title>
<meta name="description" content="__D__">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="__U__">
<link rel="alternate" hreflang="en" href="__U__">
<link rel="alternate" hreflang="x-default" href="__U__">
<meta property="og:type" content="article">
<meta property="og:site_name" content="BAER Ventilation">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="__T__">
<meta property="og:description" content="__D__">
<meta property="og:url" content="__U__">
<meta property="og:image" content="https://baer-ventilation.com/images/baer-factory-gate.webp">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">__WEB__</script>
<script type="application/ld+json">__BC__</script>
<script type="application/ld+json">__FAQ__</script>
__CSS__
</head>
<body>
__HEADER__
<main>
<section class="hero"><h1>__H1__</h1><p>__LEAD__</p></section>
<div class="body">
<div class="lead">__LEAD2__</div>
__BODY__
<h2>Frequently Asked Questions</h2>
__FAQV__
<div class="cta">
  <h2 style="color:#fff;border:none;margin:0 0 10px">Send your specification to the factory</h2>
  <p style="color:#CBD5E1">Tell us the model, mounting size, voltage and destination. We return a written quote within 24 hours.</p>
  <a href="/exhaust-fan-rfq-template">Get the RFQ template</a>
  <a href="/contact/">Contact BAER</a>
</div>
</div>
</main>
__FOOTER__
</body>
</html>
"""
    lead2 = re.sub(r"^BAER ", "BAER ", lead)
    for k, v in [("__T__", title), ("__D__", desc), ("__U__", url), ("__WEB__", web),
                 ("__BC__", bc), ("__FAQ__", fq), ("__CSS__", CSS), ("__HEADER__", HEADER),
                 ("__H1__", h1), ("__LEAD__", lead), ("__LEAD2__", lead2),
                 ("__BODY__", body), ("__FAQV__", faq_block(faqs)), ("__FOOTER__", FOOTER)]:
        head = head.replace(k, v)
    return head


# ---------------------------------------------------------------- 1. P0-2 titles
TITLE_FIX = {
    "resources.html": (
        "Exhaust Fan Resources & Buying Guides | BAER Ventilation",
        "Exhaust Fan Resources & Guides | BAER Manufacturer",
        "Exhaust fan buying guides for distributors, contractors and project buyers: fan types, Middle East climate specs, certifications and supplier checks.",
        "Factory-direct exhaust fan resources from a China manufacturer: fan types, CFM sizing, Middle East specs, certifications and supplier verification."),
    "exhaust-fans.html": (
        "Exhaust Fans: Types, Sizing & Selection | BAER Ventilation",
        "Exhaust Fans: Types, Sizing & Selection | BAER Supplier",
        "Complete exhaust fan buyer's guide: ceiling, wall, window, inline duct and silent fan types, CFM sizing, static pressure and applications. Factory-direct from BAER.",
        "Factory-direct exhaust fans: ceiling, wall, window, inline duct and silent types, CFM sizing, static pressure and Gulf specs. MOQ 100 pcs."),
}
for fn, (old_t, new_t, old_d, new_d) in TITLE_FIX.items():
    s = rd(fn)
    if new_t in s and new_d in s:
        add("SKIP", fn, "title/description already updated")
        continue
    assert s.count('<title>%s</title>' % old_t) == 1, (fn, "old title not unique")
    # meta description + social description tags carry the same string
    n_desc = s.count('content="%s"' % old_d)
    assert n_desc >= 1, (fn, "old description not found")
    if APPLY:
        s = s.replace('<title>%s</title>' % old_t, '<title>%s</title>' % new_t, 1)
        s = s.replace('content="%s"' % old_d, 'content="%s"' % new_d)
        wr(fn, s)
    add("EDIT", fn, "title %d→%d chars, description %d→%d chars"
        % (len(old_t), len(new_t), len(old_d), len(new_d)))

# ---------------------------------------------------------------- 2. Jeddah page
JED_URL = "https://baer-ventilation.com/jeddah-exhaust-fan-supplier"
JED_TITLE = "Exhaust Fan Supplier in Jeddah | BAER Ventilation"
JED_DESC = ("Factory-direct exhaust fan supplier for Jeddah and Saudi Arabia's Western Province. "
            "220V/60Hz options, SABER documentation, MOQ 100 pcs.")
JED_H1 = "Exhaust Fan Supplier in Jeddah, Saudi Arabia"
JED_LEAD = ("BAER supplies exhaust fans to Jeddah and the Western Province from its own factory in Shengzhou, China. "
            "This page explains model selection, Saudi voltage, documentation and shipment planning for buyers in the Red Sea port city.")
JED_FAQS = [
    ("Do you supply exhaust fans to Jeddah?",
     "Yes. BAER ships factory-direct exhaust fans to Jeddah and other Saudi cities. Standard MOQ is 100 pieces per model. Send your mounting size, airflow target and voltage and we confirm the model before quoting."),
    ("Which voltage applies to Saudi projects?",
     "Saudi Arabia is the only 60 Hz market in the Gulf. Specify 220 V / 60 Hz at RFQ stage. BAER's standard KLT catalogue is 220 V / 50 Hz; 60 Hz and other voltages are confirmed per OEM order."),
    ("What SABER and SASO documents can BAER provide?",
     "SABER PCoC is arranged per shipment, and SASO / G-Mark documentation is available on request. CE (XH2601E0321945GC), CCC (2024010702612682), ISO 9001 (04625Q15304R1M) and ETL (5024594) are on file. Certificates cover specific models and voltages — request the ones matching your order."),
    ("Which model suits a Jeddah apartment or hotel bathroom?",
     "For a typical guest bathroom, KLT-10B (150 m³/h) or KLT-12B (380 m³/h) works with a ducted or wall installation. For larger villas and kitchens, KLT-18B (432 m³/h) and KLT-20B (792 m³/h) give more airflow. Confirm the wall cut-out before ordering."),
    ("Does BAER publish prices or sea transit times?",
     "No. Prices are quoted per configuration and are not published. Transit time depends on the carrier, sailing schedule and customs clearance, so BAER does not print a fixed number — your quotation states the agreed shipping terms."),
]
JED_BODY = """  <h2>Why Jeddah Is a Separate Specification Case</h2>
  <p>Jeddah is Saudi Arabia's Red Sea gateway. Projects here are a mix of hotels, retail centres, villas, restaurants and light industrial buildings, all of which need continuous ventilation in hot, dusty air. Buyers usually arrive with a brand list and a target price, then discover that mounting size, frequency and documentation decide whether a fan can actually be installed. A Jeddah order should be specified by airflow and cut-out, not by the inch label on a catalogue.</p>
  <p>BAER supplies from a single factory in Shengzhou, Zhejiang, with an annual capacity of 1,000,000 units. The legal entity is Zhejiang Baer Electrical Technology Co.,ltd, registered in September 2017, with factory heritage since 2003. Every quotation names the exact model, voltage and carton packing for the destination.</p>
  %s
  <h2>What Jeddah Buyers Actually Specify</h2>
  <p>Three constraints recur in Western Province enquiries: the 60 Hz supply, high ambient heat with dust, and the need for paperwork that clears SABER. The table below maps the common application to the BAER family that normally fits. It is a starting point, not a substitute for a room calculation.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Application in Jeddah</th><th>BAER family</th><th>Why it fits</th><th>What to confirm</th></tr></thead>
    <tbody>
      <tr><td>Hotel guest bathroom / en-suite</td><td>KLT-10B, KLT-12B</td><td>150–380 m³/h, low noise, wall or shutter mounting</td><td>Cut-out, sound target, continuous duty</td></tr>
      <tr><td>Villa bathroom or utility room</td><td>KLT-18B, KLT-20B</td><td>432–792 m³/h for larger rooms and short ducts</td><td>Duct length, grille resistance</td></tr>
      <tr><td>Restaurant kitchen / small commercial</td><td>KLT-25B, KLT-30B or FA axial</td><td>1,500–1,800 m³/h for higher heat and grease load</td><td>Static pressure, cleaning access</td></tr>
      <tr><td>Ducted rooms and corridors</td><td>BXF inline duct fans</td><td>Motor sits in the duct, quieter at the room outlet</td><td>Duct diameter, access for maintenance</td></tr>
    </tbody>
  </table></div>
  <p class="note">Airflow figures are the rated values in the <a href="/exhaust-fan-model-spec-quick-reference">model specification quick reference</a>. Size the room first with the <a href="/exhaust-fan-airflow-calculation-guide">airflow calculation guide</a>; pick the model second.</p>
  %s
  <h2>KLT Models Most Often Specified for Saudi Projects</h2>
  <p>These six panel fans share one motor family. The 6 to 18 inch labels describe the mounting format; compare airflow in m³/h and the cut-out dimension before choosing. Standard KLT voltage is 220 V / 50 Hz — Saudi orders specify the 60 Hz variant at RFQ stage.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Model</th><th>Panel (mm)</th><th>Cut-out (mm)</th><th>Airflow (m³/h)</th><th>Power</th><th>Noise</th></tr></thead>
    <tbody>
      <tr><td><strong>KLT-10B</strong></td><td>200×200</td><td>160×160</td><td>150</td><td>30 W</td><td>35 dB</td></tr>
      <tr><td><strong>KLT-12B</strong></td><td>250×250</td><td>205×205</td><td>380</td><td>30 W</td><td>38 dB</td></tr>
      <tr><td><strong>KLT-18B</strong></td><td>310×310</td><td>245×245</td><td>432</td><td>40 W</td><td>42 dB</td></tr>
      <tr><td><strong>KLT-20B</strong></td><td>340×340</td><td>290×290</td><td>792</td><td>80 W</td><td>45 dB</td></tr>
      <tr><td><strong>KLT-25B</strong></td><td>400×400</td><td>330×330</td><td>1,500</td><td>120 W</td><td>48 dB</td></tr>
      <tr><td><strong>KLT-30B</strong></td><td>600×600</td><td>480×480</td><td>1,800</td><td>120 W</td><td>48 dB</td></tr>
    </tbody>
  </table></div>
  <p class="note">Carton packing is per export carton and differs by model; net weight is confirmed on the order packing list. MOQ is 100 pieces per model. Full data: <a href="/klt-series-panel-exhaust-fan">KLT series page</a>.</p>
  %s
  <h2>Heat, Dust and Continuous Duty</h2>
  <p>Jeddah's ambient heat raises the motor's working temperature, and dust narrows the effective free area of grilles and impellers. A fan that meets its rated airflow on a clean test bench will move less air once a filter or grille loads up. Specify a margin in the calculation, keep dust filters accessible, and clean on a documented schedule. For continuous operation ask for the duty rating of the exact motor, not a general catalogue statement. BAER's test bench and hi-pot checks are described on the <a href="/baer-factory-walkthrough">factory walkthrough</a>.</p>
  <p>Noise complaints in Gulf projects usually come from installation rather than the fan itself: rigid mounting into plasterboard, crushed flexible duct, or an undersized grille. The <a href="/exhaust-fan-noise-levels-guide">noise levels guide</a> covers sones versus dB(A) and mounting practice.</p>
  %s
  <h2>SABER, SASO and Certificate Scope</h2>
  <p>Saudi shipments need SABER product conformity documentation, arranged per shipment. SASO / G-Mark documentation is available on request. BAER holds CE (XH2601E0321945GC), CCC (2024010702612682), ISO 9001 (04625Q15304R1M) and ETL (5024594); CB reports are available for specific models. A certificate is never a blanket claim — always state the model and voltage when requesting documents, then check them on the <a href="/verify/">verification page</a>. Full context: <a href="/saber-saso-exhaust-fan-certification">SABER / SASO guide</a> and <a href="/exhaust-fan-certifications-guide">certifications guide</a>.</p>
  <p>SAA is not currently held; renewal is arranged per AU/NZ order. It is irrelevant to a Saudi shipment and is not quoted as a held certificate.</p>
  %s
  <h2>Planning a Shipment Through Jeddah Islamic Port</h2>
  <p>Jeddah Islamic Port handles most Western Province imports. Exported fans are packed in export cartons, then palletised or container-loaded according to model and quantity. The <a href="/exhaust-fan-container-loading-guide">container loading guide</a> lists carton counts by model. Confirm Incoterm, port of discharge, consignee details and document set before the booking is made — the same package of commercial invoice, packing list, certificate copies and bill of lading instructions is needed for every Saudi order.</p>
  <p>BAER does not publish a fixed sea transit number. Sailing schedules, transhipment and customs clearance change by carrier and season; the agreed terms belong in the written quotation, not a catalogue table.</p>
  %s
  <h2>How a Jeddah Order Moves</h2>
  <ol>
    <li><strong>Send the RFQ.</strong> Room size, target airflow, mounting type, quantity and destination. The <a href="/exhaust-fan-rfq-template">RFQ template</a> lists every field we need.</li>
    <li><strong>Confirm the model.</strong> We check cut-out, airflow, voltage and certificate scope, and flag anything that does not fit.</li>
    <li><strong>Approve the sample.</strong> Samples are made to the agreed configuration before production. MOQ is 100 pieces per model.</li>
    <li><strong>Production and testing.</strong> Motor batches run on the test bench; each order is packed to the confirmed carton specification.</li>
    <li><strong>Documents and shipment.</strong> SABER / SASO support, invoice, packing list and loading plan are issued for the named port.</li>
  </ol>
  %s
  <h2>Five Mistakes That Delay Saudi Fan Orders</h2>
  <ul>
    <li><strong>Ordering a 50 Hz model for a 60 Hz site.</strong> Saudi is the only 60 Hz Gulf market — state the frequency in the RFQ.</li>
    <li><strong>Matching by inch size only.</strong> A 6 inch panel fan and a 6 inch inline fan do not move the same air. Compare m³/h.</li>
    <li><strong>Ignoring the cut-out.</strong> The wall opening must match the installation size, not the front plate.</li>
    <li><strong>Asking for "the certificate" without a model.</strong> CE, CCC, ETL and CB documents are issued for specific configurations.</li>
    <li><strong>Specifying a fan before the duct.</strong> Static pressure changes the installed airflow; size the duct and grille first.</li>
  </ul>
  %s
  <h2>Related Pages</h2>
  <ul>
    <li><a href="/saudi-arabia-exhaust-fan-supplier">Saudi Arabia exhaust fan supplier</a> — national overview and project selection path.</li>
    <li><a href="/riyadh-exhaust-fan-supplier">Riyadh exhaust fan supplier</a> — central province and dry port.</li>
    <li><a href="/kdk-exhaust-fan-equivalent-alternative">KDK exhaust fan equivalent</a> — matching a known brand model to a BAER OEM fan.</li>
    <li><a href="/middle-east-exhaust-fan-supplier">Middle East supplier guide</a> — all Gulf markets.</li>
  </ul>
""" % (
        fig("klt-series-lineup.webp", "Six KLT panel exhaust fan sizes lined up at the BAER factory", "KLT panel fans cover 6 to 18 inch mounting formats for Saudi projects."),
        fig("baer-panel-fan-klt-front.webp", "Front view of a KLT panel exhaust fan", "Panel size and wall cut-out must be checked separately before ordering."),
        fig("panel-fan-assembly-line.webp", "Panel exhaust fans on the BAER assembly line", "KLT fans are assembled in the Shengzhou facility; MOQ is 100 pieces per model."),
        fig("baer-hi-pot-test.webp", "Hi-pot electrical safety test at the BAER factory", "Routine electrical tests are run per production batch, not replaced by catalogue claims."),
        fig("baer-certificate-wall.webp", "Certificate wall at the BAER factory", "Certificate scope is checked against the exact model and voltage before shipment."),
        fig("container-loading.webp", "Export cartons being loaded into a container", "Packing and loading are confirmed per order; no fixed transit time is published."),
        fig("baer-export-cartons-warehouse.webp", "Export cartons stacked in the BAER warehouse", "Carton counts differ by model — see the container loading guide."),
        fig("showroom-racks.webp", "BAER showroom with exhaust fan samples", "Samples are approved before production begins."),
    )

# ---------------------------------------------------------------- 3. KDK page
KDK_URL = "https://baer-ventilation.com/kdk-exhaust-fan-equivalent-alternative"
KDK_TITLE = "KDK Exhaust Fan Equivalent & Alternative | BAER"
KDK_DESC = ("Looking for a KDK exhaust fan alternative in Saudi Arabia? Compare mounting size, airflow and voltage, then match a BAER OEM equivalent.")
KDK_H1 = "KDK Exhaust Fan Equivalent and Alternative Supplier"
KDK_LEAD = ("KDK exhaust fan buyers in Saudi Arabia often need a practical alternative for a renovation, a private-label range or a project specification. "
            "BAER builds equivalent panel fans to the agreed size, airflow and voltage — this page explains how to match them correctly.")
KDK_FAQS = [
    ("Is BAER an official KDK or TAT supplier?",
     "No. BAER is not affiliated with, endorsed by, or an official supplier of KDK or TAT. BAER manufactures equivalent ventilation fans under its own brand or under an agreed OEM private label. Any comparison is a technical matching exercise from the buyer's existing specification."),
    ("Which BAER model replaces a KDK 8 inch bathroom fan?",
     "An 8 inch KDK bathroom fan is usually a small panel or wall unit. Send the nameplate, wall cut-out and measured airflow; BAER will confirm whether KLT-12B (250×250 panel, 205×205 cut-out, 380 m³/h) or KLT-10B (200×200 panel, 160×160 cut-out, 150 m³/h) matches. Never order by inch size alone."),
    ("What voltage do you build for Saudi replacement orders?",
     "Saudi Arabia runs on 220 V / 60 Hz. BAER confirms the 60 Hz configuration per order; the standard KLT catalogue is 220 V / 50 Hz. State the frequency and plug requirement in the RFQ."),
    ("Can BAER put our brand on the equivalent fan?",
     "Yes. OEM private-label orders are supported with MOQ 100 pieces per model. Confirm the brand artwork, carton marking and documentation together so the certificate scope matches the model you actually ship."),
]
KDK_BODY = """  <div class="warn"><strong>Trademark notice.</strong> BAER is not affiliated with KDK or TAT. "Equivalent" and "alternative" describe a technical match to a specification supplied by the buyer. BAER does not sell KDK or TAT products and does not use their trademarks on its fans.</div>
  %s
  <h2>Why Saudi Buyers Look for a KDK Alternative</h2>
  <p>KDK and TAT are household names in Saudi Arabia. Buyers searching for them are usually solving one of three problems: a renovation where the original model is no longer available, a project that needs a specified airflow at a different voltage, or a private-label programme that wants the same format under its own brand. In each case the useful question is not "who looks similar" but "which fan fits the cut-out, moves the required air, and arrives with the right documents".</p>
  <p>BAER manufactures KLT panel fans in six sizes, plus BXF inline duct fans and FA axial fans. That gives a buyer a route to an equivalent without changing the wall opening or the duct. The comparison below uses BAER's published figures; the original brand's figures must come from the buyer's own nameplate or datasheet.</p>
  %s
  <h2>Matching Table: Cut-Out First, Airflow Second</h2>
  <p>Use the wall opening as the first filter. A panel that is too large cannot be fitted; a panel that is too small leaves an unsealed gap. Airflow and power come second, then voltage and certificate scope.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Wall cut-out</th><th>BAER model</th><th>Front panel</th><th>Rated airflow</th><th>Power</th><th>Noise</th></tr></thead>
    <tbody>
      <tr><td>160×160 mm</td><td><strong>KLT-10B</strong></td><td>200×200 mm</td><td>150 m³/h</td><td>30 W</td><td>35 dB</td></tr>
      <tr><td>205×205 mm</td><td><strong>KLT-12B</strong></td><td>250×250 mm</td><td>380 m³/h</td><td>30 W</td><td>38 dB</td></tr>
      <tr><td>245×245 mm</td><td><strong>KLT-18B</strong></td><td>310×310 mm</td><td>432 m³/h</td><td>40 W</td><td>42 dB</td></tr>
      <tr><td>290×290 mm</td><td><strong>KLT-20B</strong></td><td>340×340 mm</td><td>792 m³/h</td><td>80 W</td><td>45 dB</td></tr>
      <tr><td>330×330 mm</td><td><strong>KLT-25B</strong></td><td>400×400 mm</td><td>1,500 m³/h</td><td>120 W</td><td>48 dB</td></tr>
      <tr><td>480×480 mm</td><td><strong>KLT-30B</strong></td><td>600×600 mm</td><td>1,800 m³/h</td><td>120 W</td><td>48 dB</td></tr>
    </tbody>
  </table></div>
  <p class="note">These are BAER's own published figures from the <a href="/klt-series-panel-exhaust-fan">KLT series page</a>. They are not KDK specifications. Do not assume a model number match without checking the original nameplate.</p>
  %s
  <h2>How to Confirm an Equivalent in Five Steps</h2>
  <ol>
    <li><strong>Photograph the nameplate.</strong> Model, voltage, frequency, power and any symbol printed on the original fan.</li>
    <li><strong>Measure the cut-out.</strong> Measure the wall opening, not only the visible front panel. Note the duct diameter if there is one.</li>
    <li><strong>State the airflow target.</strong> Use the room calculation from the <a href="/exhaust-fan-airflow-calculation-guide">airflow guide</a> rather than copying a catalogue number.</li>
    <li><strong>Confirm the frequency.</strong> Saudi is a 220 V / 60 Hz market; BAER confirms the 60 Hz variant per order.</li>
    <li><strong>Check documents.</strong> Ask for CE, CCC, ISO 9001, ETL or CB documents that name the exact model and voltage. Saudi shipments need SABER support arranged per shipment.</li>
  </ol>
  <p>If any step is missing, BAER will ask before quoting. A wrong equivalent costs more than a slow quote: it means a fan that cannot be fitted or a certificate that does not match the goods.</p>
  %s
  <h2>What BAER Can Customise on an Equivalent Order</h2>
  <p>Standard MOQ is 100 pieces per model. OEM private-label orders can specify brand artwork, carton marking, cable length and plug type. Voltage and frequency are confirmed per order. Packing data is expressed as pieces / CBM / gross weight per export carton; net weight depends on the final motor winding and cable, and is confirmed on the packing list.</p>
  %s
  <p>Prices are quoted per configuration and are not published. Send the five items above through the <a href="/exhaust-fan-rfq-template">RFQ template</a> and the factory returns a written quote within 24 hours.</p>
  %s
  <h2>Documentation and Factory Verification</h2>
  <p>BAER's legal name is Zhejiang Baer Electrical Technology Co.,ltd. CE (XH2601E0321945GC), CCC (2024010702612682), ISO 9001 (04625Q15304R1M) and ETL (5024594) are on file; CB reports are available for specific models. Certificate scope is never a blanket claim — request the document for the model being shipped. Cross-check it on the <a href="/verify/">verification page</a> and read the <a href="/exhaust-fan-certifications-guide">certifications guide</a> for how to read a scope statement.</p>
  %s
  <p>SAA is not currently held; renewal is arranged per AU/NZ order only. It does not apply to this Saudi equivalent order and is not presented as a held certificate.</p>
  %s
  <h2>Where an Equivalent Is Not the Right Answer</h2>
  <p>If the original unit is a specialised hazardous-area fan, an EC-controlled smart fan with a proprietary controller, or a fan whose duct system depends on a matched manufacturer part, a like-for-like equivalent may not be safe. In those cases BAER will say so and suggest the correct family — for example a BXF inline duct fan for a ducted application, or a certified specialist unit for a hazardous area. The <a href="/atex-iecex-explosion-proof-fan-verification">ATEX / IECEx verification guide</a> explains how to check hazardous-area claims before buying.</p>
  %s
  <h2>Related Pages</h2>
  <ul>
    <li><a href="/jeddah-exhaust-fan-supplier">Exhaust fan supplier in Jeddah</a> — Western Province selection and documentation.</li>
    <li><a href="/saudi-arabia-exhaust-fan-supplier">Saudi Arabia exhaust fan supplier</a> — national market overview.</li>
    <li><a href="/oem-private-label-exhaust-fan-guide">OEM private label guide</a> — branding and carton requirements.</li>
    <li><a href="/exhaust-fan-model-spec-quick-reference">Model specification quick reference</a> — all BAER families in one table.</li>
  </ul>
""" % (
        fig("baer-panel-fan-klt-front.webp", "KLT panel fan front view used for equivalent matching", "Start with the front panel and cut-out dimensions of the original unit."),
        fig("klt-series-lineup.webp", "KLT panel exhaust fan size lineup", "Six KLT sizes cover wall openings from 160×160 mm to 480×480 mm."),
        fig("baer-fan-types-shelf.webp", "Different BAER fan families displayed on a shelf", "Panel, inline and axial families solve different installation problems."),
        fig("motor-test-bench.webp", "Motor test bench at the BAER factory", "Rated airflow figures come from tested motor batches, not a generic catalogue."),
        fig("shaft-qc-caliper.webp", "Quality check with calipers on a fan shaft", "Dimensional checks are part of the build; the cut-out still has to be confirmed by the buyer."),
        fig("baer-certificate-wall.webp", "BAER certificate wall", "Ask for documents that name the exact model and voltage you are ordering."),
        fig("packing-cartons.webp", "Export cartons prepared for shipment", "Carton marking and packing are agreed on OEM orders."),
        fig("showroom-wall.webp", "Samples on the BAER showroom wall", "Samples are available before a production order."),
        fig("container-loading.webp", "Container loading at the factory", "Shipment documents are issued for the agreed port and consignee."),
    )

# ---------------------------------------------------------------- 4. ATEX page
ATEX_URL = "https://baer-ventilation.com/atex-iecex-explosion-proof-fan-verification"
ATEX_TITLE = "ATEX vs IECEx Fan Certificate Verification Guide"
ATEX_DESC = ("How to verify an ATEX or IECEx fan certificate: check the number, issuing body, Ex marking and model scope. BAER explains, without claiming ATEX.")
ATEX_H1 = "ATEX vs IECEx: How to Verify an Explosion-Proof Fan Certificate"
ATEX_LEAD = ("ATEX and IECEx certificate verification starts with the document, not the seller's claim. This guide shows what to check before a fan is specified for a hazardous area.")
ATEX_FAQS = [
    ("Does BAER claim ATEX or IECEx certification?",
     "No. BAER does not claim ATEX or IECEx certification and does not present its standard ventilation fans as explosion-proof. BAER supplies CE, CCC, ISO 9001 and ETL documented fans for ordinary ventilation duties. If your site is classified hazardous, source a certified unit from a specialist manufacturer and verify the certificate before ordering."),
    ("What is the difference between ATEX and IECEx?",
     "ATEX is the European regulatory framework for equipment used in potentially explosive atmospheres. IECEx is an international certification scheme. Both rely on a certificate issued by an accredited body, an Ex marking on the equipment, and a defined model scope. Neither is a marketing word that can be added to an ordinary fan."),
    ("Can a CE mark prove a fan is explosion-proof?",
     "No. A CE mark declares conformity with applicable European directives for the product as supplied. It does not by itself cover the explosive-atmosphere requirements. Ask for the ATEX certificate and the Ex marking on the nameplate, then check the certificate in the issuing body's official records."),
    ("What should I check first on a certificate?",
     "Check the certificate number, the issuing body, the exact model and series, the Ex marking, the equipment protection level, the standards listed, and whether the certificate is current. A mismatch between the certificate model and the fan nameplate invalidates the claim."),
    ("Can BAER help with a non-hazardous part of the project?",
     "Yes. BAER can supply standard panel, inline duct and axial fans for ordinary areas of the same project, with CE, CCC, ISO 9001 and ETL documentation for the exact models. Keep the hazardous-area specification separate from the ordinary ventilation schedule."),
]
ATEX_BODY = """  <div class="warn"><strong>Scope statement.</strong> BAER does not present its standard fans as ATEX / IECEx explosion-proof equipment. This page is a buyer's verification guide. It does not imply that any BAER product is certified for a hazardous area.</div>
  %s
  <h2>Why Verification Has to Come Before Selection</h2>
  <p>In a classified area, the fan is part of a safety system. A seller's description, a product photo or a generic catalogue line is not evidence. The evidence is a certificate issued for the exact model, an Ex marking that matches the equipment, and a current record with the issuing body. Getting this wrong does not just delay a shipment — it puts non-compliant equipment into a zone where an ignition could occur.</p>
  %s
  <p>Buyers often ask for "ATEX fans" and receive a quotation for a standard industrial fan with a robust motor. That is not the same thing. Use the checklist below to separate a real certified product from a descriptive claim.</p>
  %s
  <h2>ATEX and IECEx: What Each Document Means</h2>
  <p>ATEX is the European framework for equipment and protective systems intended for use in potentially explosive atmospheres. It sets the obligations for manufacturers and for the user's zoning assessment. IECEx is an international certification scheme administered through accredited certification bodies; it is widely recognised outside Europe and is often requested in Gulf and Asian projects.</p>
  <p>The two systems are not interchangeable by name. A fan certified under one scheme does not automatically carry the other. What matters is the certificate number, the issuing body, the equipment's Ex marking and the model scope printed on the document. Treat "ATEX style" or "IECEx equivalent" as unverified language until a certificate is produced.</p>
  %s
  <h2>What a Complete Certificate Pack Contains</h2>
  <div class="table-scroll"><table>
    <thead><tr><th>Item</th><th>What to look for</th><th>Why it matters</th></tr></thead>
    <tbody>
      <tr><td>Certificate number</td><td>Unique identifier issued by the certification body</td><td>The only reliable way to look the document up</td></tr>
      <tr><td>Issuing body</td><td>Accredited notified body or IECEx certification body</td><td>A self-issued "certificate" is not certification</td></tr>
      <tr><td>Ex marking</td><td>Protection concept, equipment group, temperature class and protection level</td><td>Must match the zone and the gas or dust present</td></tr>
      <tr><td>Model and series</td><td>Exact fan model, motor and variants listed</td><td>Covering a similar model does not cover yours</td></tr>
      <tr><td>Standards</td><td>Standards and edition stated on the certificate</td><td>Shows which requirements were assessed</td></tr>
      <tr><td>Status</td><td>Issue date, renewal or expiry status</td><td>An expired certificate cannot support a new order</td></tr>
    </tbody>
  </table></div>
  <p class="note">BAER's ordinary-product documents — CE, CCC, ISO 9001, ETL and CB reports — are listed on the <a href="/exhaust-fan-certifications-guide">certifications guide</a>. They are not ATEX or IECEx documents.</p>
  %s
  <h2>A Six-Step Verification Procedure</h2>
  <ol>
    <li><strong>Define the zone first.</strong> Record the area classification, gas or dust group, temperature class and ambient conditions from the site's own hazard assessment.</li>
    <li><strong>Ask for the certificate, not a description.</strong> Request the PDF or the certificate number and the issuing body's name. A product page screenshot is not enough.</li>
    <li><strong>Look it up independently.</strong> Search the issuing body's official records using the certificate number. Do not rely on a QR code alone that leads back to the seller's own site.</li>
    <li><strong>Compare the nameplate.</strong> Model, motor, voltage, Ex marking and serial information on the fan must agree with the certificate. Photograph the nameplate before shipment.</li>
    <li><strong>Check the scope statement.</strong> Some certificates cover a motor or a component only. Confirm that the complete fan assembly is included, not just the motor inside it.</li>
    <li><strong>Keep the documents with the shipment.</strong> Store the certificate, declaration and nameplate photos with the project file so the equipment can be inspected later.</li>
  </ol>
  %s
  <h2>Five Red Flags in Seller Claims</h2>
  <ul>
    <li><strong>"ATEX fan" with no certificate number.</strong> Ask for the document; stop if none is provided.</li>
    <li><strong>CE mark offered as proof.</strong> CE and explosive-atmosphere certification are different assessments.</li>
    <li><strong>Ex marking that does not match the zone.</strong> A protection concept suitable for one gas group or temperature class may be unusable in another.</li>
    <li><strong>Certificate for a different model.</strong> Suppliers sometimes show a certificate from the same product family that does not list the exact fan.</li>
    <li><strong>Pressure on time.</strong> "Ship now, documents later" is not acceptable for classified equipment.</li>
  </ul>
  %s
  <h2>What BAER Supplies for the Same Project</h2>
  <p>BAER manufactures KLT panel fans, BXF inline duct fans and FA axial fans for ordinary ventilation duties. The factory runs motor test bench and hi-pot checks per batch, and issues CE (XH2601E0321945GC), CCC (2024010702612682), ISO 9001 (04625Q15304R1M) and ETL (5024594) documentation for specific models. See the <a href="/baer-factory-walkthrough">factory walkthrough</a> and <a href="/verify/">verification page</a>.</p>
  %s
  <p>For a project that includes both classified and ordinary areas, keep two schedules: certified equipment from a specialist supplier for the hazardous zone, and BAER fans for the ordinary zones. Do not ask BAER to relabel an ordinary fan for a hazardous area — that would be a false claim, and BAER will decline it.</p>
  %s
  <h2>Related Guides</h2>
  <ul>
    <li><a href="/exhaust-fan-certifications-guide">Exhaust fan certifications guide</a> — how to read CE, CB, CCC and ETL scope.</li>
    <li><a href="/how-to-verify-china-exhaust-fan-manufacturer">Verify a China exhaust fan manufacturer</a> — company identity, factory and document checks.</li>
    <li><a href="/saber-saso-exhaust-fan-certification">SABER / SASO guide</a> — Saudi shipment documentation.</li>
    <li><a href="/exhaust-fan-supplier-audit-checklist">30-point supplier audit checklist</a> — a scored factory review.</li>
  </ul>
""" % (
        fig("motor-test-bench.webp", "Motor test bench used in routine BAER production checks", "Routine motor testing is not the same as hazardous-area certification."),
        fig("baer-hi-pot-test.webp", "Hi-pot electrical safety test at the BAER factory", "Electrical safety testing is documented per production batch."),
        fig("baer-certificate-wall.webp", "BAER certificate wall", "Ordinary-product certificates must not be presented as ATEX or IECEx documents."),
        fig("shaft-qc-caliper.webp", "Dimensional check on a fan shaft with calipers", "Nameplate and model identity must be checked against the certificate scope."),
        fig("baer-fan-housing-components.webp", "Fan housing components in the BAER factory", "A complete assembly needs to be inside the certificate scope, not only a component."),
        fig("baer-sample-room.webp", "BAER sample room with fan models", "Ask to photograph the exact model's nameplate before ordering."),
        fig("packing-cartons.webp", "Export cartons ready for shipment", "Keep certificate copies with the shipment file for later inspection."),
        fig("baer-export-cartons-stacked.webp", "Export cartons stacked in the factory", "Documents should follow the exact goods shipped, not a similar model."),
        fig("container-loading.webp", "Container loading at the BAER factory", "Separate schedules keep hazardous-area and ordinary ventilation equipment distinct."),
    )

# ---------------------------------------------------------------- 5. expansions
NOISE_ADD = """  <h2>Noise in Gulf Projects: What Changes After Installation</h2>
  <p>Catalogue noise figures are measured at a rated operating point. A fan installed in a Jeddah hotel bathroom or a Riyadh apartment behaves differently: a long flexible duct, a tight grille or dust on the impeller all raise the sound level at the room outlet. The dB(A) number on a datasheet is a starting point, not a promise about the finished room.</p>
  <p>The most common cause of a noisy installation is structure-borne vibration. Screwing a fan directly to a joist or plasterboard ceiling turns the mounting surface into a speaker. Use rubber isolation mounts or a dedicated bracket, seal the gap around the duct, and leave the grille large enough that air does not whistle through it. If the fan is ducted, check the flexible duct for crushing before blaming the motor.</p>
  %s
  <p>Dust changes the acoustic picture over time. A partially loaded filter or grille makes the motor work at a different point on its curve, which can add both airflow noise and vibration. Clean filters on a documented schedule in hot, dusty markets, and record the date. A fan that was quiet at handover can become noisy simply because nobody cleaned the grille.</p>
  %s
  <h2>Quiet Selection Checklist for Villa and Hotel Rooms</h2>
  <p>Use this checklist after you have set a target from the room table above. It is written for Gulf projects where continuous operation and heat are the norm.</p>
  <ol>
    <li><strong>Set the target at the room, not at the fan.</strong> Ask the supplier where the dB(A) figure was measured and at what static pressure.</li>
    <li><strong>Prefer an inline duct fan for bedrooms.</strong> A BXF inline fan keeps the motor outside the occupied room; the duct also absorbs sound.</li>
    <li><strong>Size the grille generously.</strong> A small grille forces high velocity and creates a whistle that no motor change will fix.</li>
    <li><strong>Specify the frequency.</strong> Saudi projects are 220 V / 60 Hz; confirm the motor variant rather than assuming a catalogue model fits.</li>
    <li><strong>Isolate the mounting.</strong> Rubber mounts or a bracket stop the ceiling becoming a resonator.</li>
    <li><strong>Keep service access.</strong> A fan that cannot be cleaned will get louder as dust builds up.</li>
  </ol>
  %s
  <h2>When a "Quiet" Fan Is Still the Wrong Fan</h2>
  <p>A low sones number only matters if the fan moves enough air. A 0.3 sone unit in a bathroom that needs 100 m³/h will run longer or fail the humidity target, and the buyer will hear a quiet fan that does not work. Size by room volume and air changes with the <a href="/exhaust-fan-airflow-calculation-guide">airflow calculation guide</a>, then choose the quietest model that meets the number. For a noisy unit already installed, the <a href="/exhaust-fan-troubleshooting-guide">troubleshooting guide</a> separates structure noise from airflow noise.</p>
""" % (
    fig("baer-white-ceiling-exhaust-fan.webp", "White ceiling exhaust fan installed in a BAER display", "Ceiling-mounted fans need isolation mounts to avoid transferring vibration into the ceiling."),
    fig("baer-inline-fan-cutaway.webp", "Cutaway of a BAER inline duct fan", "An inline duct fan places the motor away from the occupied room."),
    fig("baer-sample-room.webp", "BAER sample room with fan models on display", "Compare mounting formats before fixing the grille and duct layout."),
)

AIR_ADD = """  <h2>Three Gulf Worked Examples</h2>
  <p>The formula in the steps above is simple; the judgement is in the inputs. These three examples use the same method with conditions typical of Gulf projects. They show how room type, air changes and duct resistance change the model choice — not just the final number.</p>
  <h3>Jeddah hotel guest bathroom</h3>
  <p>A guest bathroom of 2.5 m × 2.0 m × 2.6 m is 13 m³. At 8 ACH the target is 104 m³/h. Add roughly 15%% for a short duct and a grille, and the installed fan needs about 120 m³/h. KLT-10B gives 150 m³/h at 30 W, so it meets the target with margin. The specification should state 220 V / 60 Hz for Saudi, a 160×160 mm cut-out, and a target below 35 dB(A) at the room.</p>
  <h3>Dammam villa kitchen</h3>
  <p>A kitchen of 4 m × 3.5 m × 2.7 m is 37.8 m³. Kitchens need 15–20 ACH because of heat and cooking moisture, so the lower target is 567 m³/h. With duct and filter allowance the fan should deliver around 650 m³/h. KLT-20B (792 m³/h, 80 W) fits a wall installation; a BXF-150 inline fan (620 m³/h) is close but leaves no allowance for a long duct, so the next size up should be checked. A cooker hood is a separate extraction path and is not included in this room calculation.</p>
  <h3>Riyadh small office or retail back room</h3>
  <p>A back room of 6 m × 5 m × 3 m is 90 m³. At 8 ACH the target is 720 m³/h. With a modest duct allowance, specify around 830 m³/h. KLT-25B (1,500 m³/h) is oversized for continuous use; KLT-20B (792 m³/h) is near the target and should be checked against the actual duct length. Where the duct run is long, the <a href="/exhaust-fan-performance-curve-guide">performance curve guide</a> explains why rated airflow is not installed airflow.</p>
  %s
  %s
  <h2>From m³/h to a Model: Reading the KLT Table</h2>
  <p>Once you have a target airflow, pick the smallest model that meets it after allowances. The table below is the KLT range used in the examples. All figures are rated values from the <a href="/exhaust-fan-model-spec-quick-reference">specification quick reference</a>, not site-measured results.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Model</th><th>Cut-out (mm)</th><th>Airflow (m³/h)</th><th>Power</th><th>Typical fit</th></tr></thead>
    <tbody>
      <tr><td><strong>KLT-10B</strong></td><td>160×160</td><td>150</td><td>30 W</td><td>Small bathroom, en-suite</td></tr>
      <tr><td><strong>KLT-12B</strong></td><td>205×205</td><td>380</td><td>30 W</td><td>Family bathroom, hotel room</td></tr>
      <tr><td><strong>KLT-18B</strong></td><td>245×245</td><td>432</td><td>40 W</td><td>Larger bathroom, utility room</td></tr>
      <tr><td><strong>KLT-20B</strong></td><td>290×290</td><td>792</td><td>80 W</td><td>Kitchen, small office</td></tr>
      <tr><td><strong>KLT-25B</strong></td><td>330×330</td><td>1,500</td><td>120 W</td><td>Large kitchen, light commercial</td></tr>
      <tr><td><strong>KLT-30B</strong></td><td>480×480</td><td>1,800</td><td>120 W</td><td>Open kitchen, large room</td></tr>
    </tbody>
  </table></div>
  %s
  %s
  <h2>Why Installed Airflow Drops in Hot, Dusty Locations</h2>
  <p>Rated airflow assumes a clean fan at a defined static pressure. In Jeddah, Dammam and Riyadh, three things reduce the delivered number: dust loading on the grille or filter, high ambient temperature changing the motor operating point, and flexible duct that is crushed or longer than the calculation assumed. If the design has no margin, the room will miss its air-change target even though the fan itself is correct.</p>
  <p>Build the margin into the calculation, keep the duct short and straight where possible, and make filters accessible for cleaning. BAER's <a href="/exhaust-fan-middle-east-climate">Middle East climate guide</a> covers heat and dust selection; the <a href="/exhaust-fan-maintenance-guide">maintenance guide</a> sets out a cleaning schedule. For a factory or warehouse, use the heat-load method in the <a href="/industrial-exhaust-fans">industrial exhaust fans guide</a> instead of ACH alone.</p>
  %s
  %s
""" % (
    fig("fan-size-lineup.webp", "BAER fan sizes shown side by side", "Compare cut-out and airflow, not the inch label, when choosing a model."),
    fig("baer-fan-types-shelf.webp", "BAER fan families on display", "Panel, inline and axial families suit different duct layouts."),
    fig("baer-export-cartons-warehouse.webp", "BAER export cartons in the warehouse", "Carton sizes are model-specific; confirm packing before a project order."),
    fig("baer-panel-fan-display.webp", "Panel exhaust fan display at BAER", "KLT panel fans cover 150 to 1,800 m³/h."),
    fig("baer-hi-pot-test.webp", "Hi-pot test bench at the BAER factory", "Rated figures are backed by routine production testing."),
    fig("baer-sample-room.webp", "BAER sample room with fan models", "Samples can be checked against the room calculation before production."),
)

# ---------------------------------------------------------------- apply helpers
# new pages
for fn, content in [
    ("jeddah-exhaust-fan-supplier.html",
     page(JED_TITLE, JED_DESC, JED_URL, JED_H1, JED_LEAD, JED_BODY, JED_FAQS, "Jeddah Supplier")),
    ("kdk-exhaust-fan-equivalent-alternative.html",
     page(KDK_TITLE, KDK_DESC, KDK_URL, KDK_H1, KDK_LEAD, KDK_BODY, KDK_FAQS, "KDK Equivalent")),
    ("atex-iecex-explosion-proof-fan-verification.html",
     page(ATEX_TITLE, ATEX_DESC, ATEX_URL, ATEX_H1, ATEX_LEAD, ATEX_BODY, ATEX_FAQS, "ATEX Verification")),
]:
    if os.path.exists(os.path.join(ROOT, fn)):
        add("SKIP", fn, "page already exists")
    else:
        if APPLY:
            wr(fn, content)
        add("ADD", fn, "%d bytes" % len(content.encode("utf-8")))

# expansions
for fn, anchor, block, marker, label in [
    ("exhaust-fan-noise-levels-guide.html",
     '  <h2 id="faq">Frequently asked questions</h2>', NOISE_ADD, "Noise in Gulf Projects", "3 figures + 2 sections"),
    ("exhaust-fan-airflow-calculation-guide.html",
     '  <h2 id="faq">Frequently Asked Questions</h2>', AIR_ADD, "Three Gulf Worked Examples", "6 figures + 3 sections"),
]:
    s = rd(fn)
    if marker in s:
        add("SKIP", fn, "expansion already applied")
        continue
    assert s.count(anchor) == 1, (fn, "FAQ anchor not unique: %d" % s.count(anchor))
    if APPLY:
        nl = "\r\n" if s.count("\r\n") > s.count("\n") / 2 else "\n"
        ins = block.replace("\n", nl) + nl + nl
        s = s.replace(anchor, ins + anchor, 1)
        wr(fn, s)
    add("EDIT", fn, label)

# sitemap
sp = "sitemap.xml"
s = rd(sp)
urls = [JED_URL, KDK_URL, ATEX_URL]
miss = [u for u in urls if u not in s]
if not miss:
    add("SKIP", sp, "all 3 URLs present")
else:
    needle = "</urlset>"
    assert s.count(needle) == 1, "sitemap closing tag not unique"
    entries = "".join("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n" % (u, DATE) for u in miss)
    if APPLY:
        wr(sp, s.replace(needle, entries + needle, 1))
    add("EDIT", sp, "%d URL entries" % len(miss))

# llms.txt
lp = "llms.txt"
s = rd(lp)
llms_lines = [
    "- [Jeddah Exhaust Fan Supplier](%s): Red Sea port city buying guide — 220V/60Hz models, SABER documents and KLT model selection.\n" % JED_URL,
    "- [KDK Exhaust Fan Equivalent](%s): match a KDK fan specification to a BAER OEM panel fan by cut-out, airflow and voltage.\n" % KDK_URL,
    "- [ATEX / IECEx Certificate Verification](%s): buyer's checklist for certificate number, issuing body, Ex marking and model scope. BAER makes no ATEX claim.\n" % ATEX_URL,
]
todo = [l for l in llms_lines if l.strip().split("]")[1].split("(")[1].split(")")[0] not in s]
if not todo:
    add("SKIP", lp, "all 3 lines present")
else:
    anchor = "- [Specification Quick Reference](https://baer-ventilation.com/exhaust-fan-model-spec-quick-reference):"
    assert s.count(anchor) == 1, "llms anchor not unique"
    idx = s.index(anchor)
    eol = s.index("\n", idx) + 1
    if APPLY:
        wr(lp, s[:eol] + "".join(todo) + s[eol:])
    add("EDIT", lp, "%d lines" % len(todo))

# resources cards
rp = "resources.html"
s = rd(rp)
card_specs = [
    ("Saudi City", "Exhaust Fan Supplier in Jeddah",
     "Western Province guide: 220V/60Hz selection, SABER documentation and shipment planning through Jeddah Islamic Port.",
     "/jeddah-exhaust-fan-supplier"),
    ("Equivalent", "KDK Exhaust Fan Equivalent &amp; Alternative",
     "Match a KDK specification to a BAER OEM panel fan by cut-out, airflow and voltage. Not affiliated with KDK.",
     "/kdk-exhaust-fan-equivalent-alternative"),
    ("Verification", "ATEX vs IECEx Certificate Verification",
     "Buyer's checklist for certificate number, issuing body, Ex marking and model scope. BAER makes no ATEX certification claim.",
     "/atex-iecex-explosion-proof-fan-verification"),
]
todo = [c for c in card_specs if c[3] not in s]
if not todo:
    add("SKIP", rp, "all 3 cards present")
else:
    anchor = '<article class="card"><span class="tag">Specification</span>'
    assert s.count(anchor) == 1, "resources card anchor not unique"
    cards = "".join(
        '<article class="card"><span class="tag">%s</span><h2>%s</h2><p>%s</p><a href="%s">Read the guide →</a></article>\n'
        % c for c in todo)
    if APPLY:
        wr(rp, s.replace(anchor, cards + anchor, 1))
    add("EDIT", rp, "%d cards" % len(todo))

# Saudi page inbound links
fn = "saudi-arabia-exhaust-fan-supplier.html"
s = rd(fn)
todo = [u for u in ["/jeddah-exhaust-fan-supplier", "/kdk-exhaust-fan-equivalent-alternative",
                    "/atex-iecex-explosion-proof-fan-verification"] if u not in s]
if not todo:
    add("SKIP", fn, "all 3 inbound links present")
else:
    anchor = '    <li><a href="/exhaust-fan-container-loading-guide" style="color:#C0392B;font-weight:700;text-decoration:none;">Container Loading Guide</a> — 20GP / 40HQ quantities per model</li>'
    assert s.count(anchor) == 1, "saudi link anchor not unique"
    links = "".join('    <li><a href="%s" style="color:#C0392B;font-weight:700;text-decoration:none;">%s</a></li>\n'
                    % (u, name) for u, name in [
        ("/jeddah-exhaust-fan-supplier", "Exhaust Fan Supplier in Jeddah"),
        ("/kdk-exhaust-fan-equivalent-alternative", "KDK Exhaust Fan Equivalent &amp; Alternative"),
        ("/atex-iecex-explosion-proof-fan-verification", "ATEX vs IECEx Certificate Verification")] if u in todo)
    if APPLY:
        wr(fn, s.replace(anchor, anchor + "\n" + links.rstrip("\n"), 1))
    add("EDIT", fn, "%d inbound links" % len(todo))

print("=== %s ===" % ("APPLY" if APPLY else "DRY-RUN"))
for act, name, note in changes:
    print("  [%s] %-52s %s" % (act, name, note))
print("total", len(changes))
