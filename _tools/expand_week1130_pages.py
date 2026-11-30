# -*- coding: utf-8 -*-
"""Add depth to the three pages created by build_week1130.py.

Targets from the 11-30 competitor report: Jeddah ~2000 words, KDK ~1800,
ATEX ~2200. Existing pages are 1515 / 1257 / 1323 visible words. This script
adds sourced, non-duplicative sections before the FAQ heading. Idempotent.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
changes = []


def rd(n):
    return open(os.path.join(ROOT, n), "rb").read().decode("utf-8")


def crlf(s):
    return s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")


def wr(n, s):
    open(os.path.join(ROOT, n), "wb").write(crlf(s))


def fig(src, alt, cap):
    return ('<figure><img src="/images/%s" alt="%s" width="960" height="720" loading="lazy">'
            '<figcaption>%s</figcaption></figure>'
            % (src, alt.replace('"', "&quot;"), cap.replace('"', "&quot;")))


JED = """  <h2>Wall Panel, Inline Duct or Axial: Choosing the Right Format</h2>
  <p>Jeddah buyers often ask which family to use before they have fixed the duct layout. The answer depends on where the fan sits and how much resistance the air meets. A wall panel fan is the simplest option for a bathroom with a short duct or direct wall outlet. An inline duct fan keeps the motor away from the room and is quieter at the outlet, but needs accessible duct space. An axial fan moves large volumes at low pressure and suits open kitchens or utility areas, not long duct runs.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Format</th><th>Best use in Jeddah</th><th>Strength</th><th>Watch point</th></tr></thead>
    <tbody>
      <tr><td>KLT wall / panel</td><td>Bathrooms, en-suites, small kitchens</td><td>Simple wall cut-out; 150–1,800 m³/h across six sizes</td><td>Cut-out must match the wall opening exactly</td></tr>
      <tr><td>BXF inline duct</td><td>Bedrooms, corridors, ducted bathrooms</td><td>Motor outside the room; duct absorbs sound</td><td>Add static pressure for duct length and grilles</td></tr>
      <tr><td>FA axial</td><td>Open kitchens, workshops, loading areas</td><td>High airflow at low pressure</td><td>Not for long or restrictive duct systems</td></tr>
    </tbody>
  </table></div>
  <p class="note">Selection starts with room volume and air changes. See the <a href="/panel-fan-vs-axial-fan-vs-inline-fan">family comparison guide</a> and the <a href="/exhaust-fan-performance-curve-guide">performance curve guide</a>.</p>
__FIG1__
  <h2>Packing and Carton Planning for a Jeddah Order</h2>
  <p>Export packing is model-specific. The figures below are pieces, cubic metres and gross weight per export carton, taken from the published KLT table. They are useful for an early container estimate; the final packing list is issued with the order. Net weight is not printed in the catalogue because it varies with motor winding, cable length and plug type.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Model</th><th>Pieces per carton</th><th>CBM per carton</th><th>Gross weight per carton</th><th>Airflow</th></tr></thead>
    <tbody>
      <tr><td>KLT-10B</td><td>20</td><td>0.108</td><td>18.05 kg</td><td>150 m³/h</td></tr>
      <tr><td>KLT-12B</td><td>12</td><td>0.142</td><td>14.55 kg</td><td>380 m³/h</td></tr>
      <tr><td>KLT-18B</td><td>10</td><td>0.172</td><td>16.00 kg</td><td>432 m³/h</td></tr>
      <tr><td>KLT-20B</td><td>8</td><td>0.189</td><td>16.70 kg</td><td>792 m³/h</td></tr>
      <tr><td>KLT-25B</td><td>4</td><td>0.157</td><td>12.50 kg</td><td>1,500 m³/h</td></tr>
      <tr><td>KLT-30B</td><td>1</td><td>0.118</td><td>6.25 kg</td><td>1,800 m³/h</td></tr>
    </tbody>
  </table></div>
  <p class="note">A 100-piece KLT-10B order is 5 cartons; the same quantity of KLT-30B is 100 cartons. That difference drives freight planning more than the fan's physical size suggests. Full detail: <a href="/exhaust-fan-container-loading-guide">container loading guide</a>.</p>
__FIG2__
  <h2>Worked Example: A Jeddah Hotel Bathroom Floor</h2>
  <p>Imagine a floor with 40 guest bathrooms, each 2.5 m × 2 m × 2.6 m. That is 13 m³ per room. At 8 air changes per hour the target is 104 m³/h per room. Allow about 15% for a short duct and grille and the design target becomes roughly 120 m³/h. KLT-10B at 150 m³/h meets it with margin, and a 100-piece order covers two and a half floors of this layout.</p>
  <p>The specification sent to the factory should then state: 220 V / 60 Hz, 160×160 mm cut-out, target below 35 dB(A) at the room, shutter or grille type, carton marking and the Saudi document set. If the contractor changes the duct length mid-project, recalculate before increasing the model — a shorter duct may already have enough margin. This is the same method used in the <a href="/exhaust-fan-airflow-calculation-guide">airflow guide</a>, applied to a repeated hotel layout.</p>
  <h2>What to Put in a Jeddah RFQ</h2>
  <ul>
    <li>Room dimensions and application, or a repeated-room count.</li>
    <li>Existing wall opening or duct diameter, with a photo if available.</li>
    <li>Target airflow and whether the figure was calculated or copied from another fan.</li>
    <li>Supply frequency and voltage — 220 V / 60 Hz for Saudi projects.</li>
    <li>Quantity per model; MOQ is 100 pieces per model.</li>
    <li>Destination port, consignee and required document set.</li>
    <li>Any private-label artwork or carton marking requirement.</li>
  </ul>
  <p>Send these seven items and BAER confirms the model, packing and documents before quoting. The <a href="/exhaust-fan-rfq-template">RFQ template</a> follows the same order.</p>
"""

KDK = """  <h2>Five Data Fields a Buyer Must Supply</h2>
  <p>An equivalent can only be confirmed when the original specification is known. The five fields below are the minimum. They also protect the buyer from receiving a fan that looks right but cannot be installed.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Field</th><th>Where to find it</th><th>What BAER does with it</th></tr></thead>
    <tbody>
      <tr><td>Model name</td><td>Nameplate on the old fan</td><td>Records the reference; does not imply an official fit</td></tr>
      <tr><td>Cut-out dimension</td><td>Measured wall opening</td><td>First filter for KLT model selection</td></tr>
      <tr><td>Rated airflow</td><td>Old datasheet or calculation</td><td>Sets the minimum m³/h for the replacement</td></tr>
      <tr><td>Voltage and frequency</td><td>Nameplate</td><td>Confirms the 220 V / 60 Hz Saudi variant</td></tr>
      <tr><td>Installation type</td><td>Site photo</td><td>Decides panel, inline duct or axial family</td></tr>
    </tbody>
  </table></div>
  <p class="note">The original brand's figures are the buyer's responsibility to supply. BAER's own published figures are on the <a href="/exhaust-fan-model-spec-quick-reference">specification quick reference</a>.</p>
__FIG1__
  <h2>Private-Label Equivalent: How the Order Runs</h2>
  <p>Buyers building their own fan range often want the familiar panel format under their own brand. BAER supports OEM private-label orders from MOQ 100 pieces per model. The artwork, carton marking, cable length and plug type are agreed before production so that the goods, the invoice and the certificate scope describe the same model.</p>
  <ol>
    <li><strong>Agree the technical match.</strong> Cut-out, airflow, voltage and noise target are fixed first.</li>
    <li><strong>Approve artwork.</strong> Brand mark and carton layout are signed off before tooling or printing.</li>
    <li><strong>Build and inspect a sample.</strong> The sample is checked against the agreed configuration.</li>
    <li><strong>Confirm documents.</strong> CE, CCC, ISO 9001, ETL or CB documents are requested for the exact model.</li>
    <li><strong>Produce and pack.</strong> Carton marking matches the approved artwork and the packing list.</li>
  </ol>
  <p>The <a href="/oem-private-label-exhaust-fan-guide">OEM private label guide</a> carries the full artwork and packing checklist. Do not ask BAER to print another company's trademark on a fan — that is a different request from building an equivalent under your own brand.</p>
  <h2>Installation Checks After an Equivalent Arrives</h2>
  <p>An equivalent fan is only successful once it is fitted. Check the wall opening before removing the old unit, confirm the mounting holes, and seal the gap around the duct with a material suitable for the site temperature. On a 60 Hz supply, verify the motor nameplate before energising. Measure airflow after installation and compare it with the design target rather than with the catalogue figure.</p>
  <p>If the room is noisy after fitting, check the grille and the duct before assuming the fan is at fault. The <a href="/exhaust-fan-noise-levels-guide">noise levels guide</a> and <a href="/exhaust-fan-troubleshooting-guide">troubleshooting guide</a> cover those checks. BAER can advise on the selection, but the installed result also depends on the contractor's work.</p>
__FIG2__
  <h2>Equivalent vs Genuine: What the Words Mean</h2>
  <p>"Equivalent" means the BAER fan meets a technical specification supplied by the buyer. It does not mean the fan is made by KDK, uses KDK parts, or is covered by KDK's warranty. "Alternative supplier" means BAER is the manufacturer of the replacement. Both phrases are used deliberately on this page to avoid misleading a buyer who is searching for an original brand.</p>
  <p>If a project specification insists on a named brand and does not allow an equivalent, BAER is not the right source. If the specification allows an equivalent backed by a documented size, airflow, voltage and certificate pack, BAER can quote it. Ask the consultant or main contractor to confirm the substitution rules in writing before the order is placed.</p>
"""

ATEX = """  <h2>Zones, Gas Groups and Temperature Classes</h2>
  <p>Before reading a certificate, the buyer needs the site's classification. A hazardous area is divided into zones by how often an explosive atmosphere is expected. Gas and dust areas use different zone numbering, and equipment is marked with a protection concept suited to that zone. A fan marked for one gas group or temperature class is not automatically suitable for another.</p>
  <div class="table-scroll"><table>
    <thead><tr><th>Question</th><th>Where the answer comes from</th><th>Why it changes the fan</th></tr></thead>
    <tbody>
      <tr><td>Is the area gas or dust?</td><td>Site hazard study</td><td>Different protection concepts apply</td></tr>
      <tr><td>Which zone?</td><td>Area classification drawing</td><td>Determines the required equipment protection level</td></tr>
      <tr><td>Which substance?</td><td>Process list</td><td>Determines gas or dust group and temperature class</td></tr>
      <tr><td>What ambient temperature?</td><td>Site conditions</td><td>Affects the temperature class margin</td></tr>
      <tr><td>Is the fan inside or outside the zone?</td><td>Layout drawing</td><td>A fan outside the zone may not need hazardous certification</td></tr>
    </tbody>
  </table></div>
  <p class="note">This is a buyer's checklist, not a classification service. The site's own hazard study governs. BAER supplies standard fans for ordinary areas and makes no hazardous-area claim.</p>
__FIG1__
  <h2>The Documents to Request From a Supplier</h2>
  <p>Ask for a defined pack, not a general assurance. A complete pack lets an engineer check the certificate independently before the purchase order is issued.</p>
  <ol>
    <li><strong>Certificate copy</strong> showing number, issuing body, model scope and status.</li>
    <li><strong>Declaration of conformity</strong> referring to the same certificate and model.</li>
    <li><strong>Nameplate photograph</strong> showing the Ex marking and serial data.</li>
    <li><strong>Technical datasheet</strong> for the exact variant, including motor and voltage.</li>
    <li><strong>Installation and maintenance instructions</strong> with any conditions stated on the certificate.</li>
    <li><strong>Statement of scope</strong> confirming the complete fan assembly is covered, not just the motor.</li>
  </ol>
  <p>If a supplier will not release these until after payment, treat that as a stopping point. Certified equipment is a documented product; the documents exist before the goods are made.</p>
  <h2>What Goods-Receipt Inspection Looks Like</h2>
  <p>When the fan arrives, compare the physical unit with the documents before installation. Photograph the nameplate, check the Ex marking character by character against the certificate, and confirm the model and serial number. Check that any cable gland, terminal box and certification label are present and undamaged. File the photographs with the certificate and the delivery note.</p>
  <p>Any mismatch — a different motor, a missing label, a marking that does not match the certificate — should be raised with the supplier before the fan is installed. Once installed in a classified area, proving which unit was delivered becomes much harder.</p>
__FIG2__
  <h2>Four Misconceptions That Cause Bad Orders</h2>
  <div class="table-scroll"><table>
    <thead><tr><th>Misconception</th><th>Reality</th></tr></thead>
    <tbody>
      <tr><td>"Industrial duty means explosion-proof."</td><td>Industrial construction is not a certification. Look for the certificate and Ex marking.</td></tr>
      <tr><td>"CE covers everything."</td><td>CE and explosive-atmosphere certification are separate assessments.</td></tr>
      <tr><td>"The motor certificate covers the fan."</td><td>Check whether the certificate names the complete assembly or only a component.</td></tr>
      <tr><td>"Same series means same coverage."</td><td>The exact model and variant must appear in the certificate scope.</td></tr>
    </tbody>
  </table></div>
  <h2>Questions to Ask Before Issuing a Purchase Order</h2>
  <ul>
    <li>What is the certificate number and which body issued it?</li>
    <li>Does the certificate name this exact fan model and motor?</li>
    <li>Does the Ex marking match the zone, gas or dust group and temperature class?</li>
    <li>Is the certificate current, and where can it be verified independently?</li>
    <li>Will the documents be supplied with the shipment rather than after it?</li>
    <li>Who is responsible if the delivered unit does not match the certificate?</li>
  </ul>
  <p>If any answer is vague, stop. For the ordinary ventilation parts of the same project, BAER can supply documented panel, inline and axial fans — see the <a href="/exhaust-fans">fan type guide</a> and the <a href="/exhaust-fan-certifications-guide">certifications guide</a>. Keep that schedule separate from any classified-area equipment.</p>
__FIG3__
"""

ADD = {
    "jeddah-exhaust-fan-supplier.html": (
        JED,
        [("__FIG1__", fig("baer-green-shutter-panel-fan.webp", "Green shutter panel exhaust fan", "A shutter panel fan suits a direct wall outlet; check the cut-out before ordering.")),
         ("__FIG2__", fig("baer-cartons-on-pallets.webp", "BAER export cartons on pallets", "Carton counts differ sharply by model — plan the container from the real packing data."))],
        "Packing and Carton Planning"),
    "kdk-exhaust-fan-equivalent-alternative.html": (
        KDK,
        [("__FIG1__", fig("baer-green-shutter-panel-fan.webp", "Panel exhaust fan with shutter", "The wall format must be confirmed before an equivalent is ordered.")),
         ("__FIG2__", fig("baer-ceiling-fan-duct-rear.webp", "Rear view of a ceiling exhaust fan with duct connection", "Duct diameter and mounting format decide whether a panel fan is the right replacement."))],
        "Private-Label Equivalent"),
    "atex-iecex-explosion-proof-fan-verification.html": (
        ATEX,
        [("__FIG1__", fig("baer-factory-sign-legal-name.webp", "BAER factory sign showing the legal company name", "Check the legal entity on documents against the company you are actually buying from.")),
         ("__FIG2__", fig("carton-instruction.webp", "Packing instruction document on a carton", "Keep document checks with the goods; a mismatch should be raised before installation.")),
         ("__FIG3__", fig("baer-warehouse-aisle.webp", "BAER warehouse aisle with stacked stock", "Ordinary ventilation stock and classified-area equipment belong on separate schedules."))],
        "Zones, Gas Groups and Temperature Classes"),
}

anchor = '<h2>Frequently Asked Questions</h2>'
for fn, (block, figs, marker) in ADD.items():
    s = rd(fn)
    if marker in s:
        print("  [SKIP] %s already expanded" % fn)
        continue
    assert s.count(anchor) == 1, (fn, "FAQ anchor count %d" % s.count(anchor))
    for token, html in figs:
        block = block.replace(token, html)
    if APPLY:
        nl = "\r\n" if s.count("\r\n") > s.count("\n") / 2 else "\n"
        ins = block.replace("\n", nl) + nl + nl
        wr(fn, s.replace(anchor, ins + anchor, 1))
    print("  [%s] %-52s %d bytes" % ("APPLY" if APPLY else "DRY", fn, len(block.encode("utf-8"))))
