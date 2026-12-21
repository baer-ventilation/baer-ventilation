# -*- coding: utf-8 -*-
"""
Land two Reddit->Blog drafts on 2026-12-21.
A) rigid vs flexible duct -> noise guide + installation guide
B) sizing by heat load -> industrial-exhaust-fans
All figures quoted from on-site pages. EOL preserved per file (CRLF/LF/CRLF).
Usage: python _tools/land_two_drafts_1221.py [--apply]
"""
import os
import sys

APPLY = "--apply" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep


def load(path):
    with open(ROOT + path, "rb") as f:
        return f.read()


def save(path, data):
    with open(ROOT + path, "wb") as f:
        f.write(data)


def rep(data, old, new, label, expect=1):
    """byte-level exact replace; returns new data; aborts if count != expect"""
    n = data.count(old)
    if n != expect:
        raise SystemExit("ABORT %s: found %d, expected %d" % (label, n, expect))
    if APPLY:
        print("  [apply] %s x%d" % (label, n))
        return data.replace(old, new, expect)
    print("  [dry]   %s x%d OK" % (label, n))
    return data


def crlf(s):
    """normalize a python str literal to CRLF bytes"""
    return s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")


def lf(s):
    return s.replace("\r\n", "\n").encode("utf-8")


# ---------------------------------------------------------------- A1: NOISE GUIDE (CRLF)
def noise_guide():
    p = "exhaust-fan-noise-levels-guide.html"
    d = load(p)
    if b'id="rigid-vs-flex"' in d:
        print("A1 noise-guide: already applied, skip")
        return

    # visible section, inserted before Sones vs dB(A)
    anchor = b'<h2 id="sones-vs-dba">Sones vs dB(A): Reading Both Scales</h2>'
    section = """<h2 id="rigid-vs-flex">Rigid vs Flexible Duct: Airflow and Noise</h2>
  <p>Duct choice is the most common reason a fan that measures quiet on paper sounds loud in the room. A flexible duct that is long, sagging or compressed adds resistance and turbulence; a rigid main run holds its diameter and keeps the fan near its rated point. Use rigid for the main run and flexible only as a short vibration-isolating connector at the fan spigot.</p>
  <table class="compare-table">
    <tr><th>Factor</th><th>Rigid duct (main run)</th><th>Flexible duct (short connector only)</th></tr>
    <tr><td>Inner surface</td><td>Smooth wall, low friction, stable airflow</td><td>Corrugated wall adds turbulence and resistance</td></tr>
    <tr><td>Shape in service</td><td>Holds its diameter on long runs</td><td>Sags or gets crushed; a kink can cut delivered airflow sharply</td></tr>
    <tr><td>Noise</td><td>No added airflow hiss</td><td>Turbulent air through a crushed or bent flex adds hiss</td></tr>
    <tr><td>Condensation and dust</td><td>Easy to wipe clean, less moisture held</td><td>Ridges trap dust and hold condensate</td></tr>
    <tr><td>Where to use it</td><td>The main duct from fan to outlet</td><td>A short, fully extended join at the fan to absorb vibration</td></tr>
  </table>
  <p>Keep the flex short, pull it fully extended and seal the joint. For the resistance math behind this, see the <a href="/exhaust-fan-airflow-calculation-guide" style="color:#C0392B;font-weight:700;text-decoration:none;">airflow calculation guide</a>; for the physical fitting sequence see the <a href="/panel-exhaust-fan-installation-guide" style="color:#C0392B;font-weight:700;text-decoration:none;">installation guide</a>. On long runs where static pressure matters, a mixed-flow <a href="/product-inline-duct-fan" style="color:#C0392B;font-weight:700;text-decoration:none;">inline duct fan</a> (100&ndash;315 mm, 290&ndash;2,200 m&sup3;/h, up to 693 Pa) holds airflow far better than a wall fan on flex.</p>

"""
    d = rep(d, anchor, crlf(section) + anchor, "noise: rigid-vs-flex section")

    # FAQ visible: append 4 items after the last existing faq-item (inline duct fans one)
    faq_anchor = '''    <details>
      <summary>Are inline duct fans quieter than wall fans? <span class="icon">＋</span></summary>
      <div class="ans">Yes, typically by 5-10 dB at the room, because the motor sits inside the duct away from the occupied space and the duct itself absorbs sound. This is the standard approach for bedrooms and hotel guest bathrooms.</div>
    </details>
  </div>
'''
    faq_new = """    <details>
      <summary>Are inline duct fans quieter than wall fans? <span class="icon">＋</span></summary>
      <div class="ans">Yes, typically by 5-10 dB at the room, because the motor sits inside the duct away from the occupied space and the duct itself absorbs sound. This is the standard approach for bedrooms and hotel guest bathrooms.</div>
    </details>
  </div>
  <div class="faq-item">
    <details>
      <summary>Rigid or flexible duct for an exhaust fan? <span class="icon">＋</span></summary>
      <div class="ans">Rigid for the main run; flexible only as a short vibration-isolating connector at the fan spigot. A long or crushed flex run adds resistance and noise, so keep it short and fully extended.</div>
    </details>
  </div>
  <div class="faq-item">
    <details>
      <summary>Does flexible duct reduce airflow? <span class="icon">＋</span></summary>
      <div class="ans">Yes. Corrugated walls, sagging and compression all add resistance; a crushed run can cut delivered airflow sharply. If the fan sounds loud or feels weak, check the duct before blaming the motor.</div>
    </details>
  </div>
  <div class="faq-item">
    <details>
      <summary>Why is my new fan noisy after installation? <span class="icon">＋</span></summary>
      <div class="ans">Check for a crushed or kinked flex duct and an undersized outlet before assuming the fan is faulty. See the diagnose section above for the full checklist.</div>
    </details>
  </div>
  <div class="faq-item">
    <details>
      <summary>Can I connect flexible duct directly to a rigid pipe? <span class="icon">＋</span></summary>
      <div class="ans">Yes. Use a proper transition coupling, keep the flex short and fully extended, and seal the joint so air does not leak at the join.</div>
    </details>
  </div>
"""
    d = rep(d, crlf(faq_anchor), crlf(faq_new), "noise: 4 FAQ visible")

    # JSON-LD: append 4 Question objects to FAQPage mainEntity
    jl_tail = '"}}]}</script>'
    jl_old = 'hotel guest bathrooms."}}]}</script>'
    jl_new = ('hotel guest bathrooms."}},'
              '{"@type": "Question", "name": "Rigid or flexible duct for an exhaust fan?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Rigid for the main run; flexible only as a short vibration-isolating connector at the fan spigot. A long or crushed flex run adds resistance and noise, so keep it short and fully extended."}},'
              '{"@type": "Question", "name": "Does flexible duct reduce airflow?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Yes. Corrugated walls, sagging and compression all add resistance; a crushed run can cut delivered airflow sharply. If the fan sounds loud or feels weak, check the duct before blaming the motor."}},'
              '{"@type": "Question", "name": "Why is my new fan noisy after installation?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Check for a crushed or kinked flex duct and an undersized outlet before assuming the fan is faulty. See the diagnose section above for the full checklist."}},'
              '{"@type": "Question", "name": "Can I connect flexible duct directly to a rigid pipe?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Yes. Use a proper transition coupling, keep the flex short and fully extended, and seal the joint so air does not leak at the join."}}'
              ']}</script>')
    d = rep(d, jl_old.encode("utf-8"), jl_new.encode("utf-8"), "noise: 4 FAQ JSON-LD")

    # dateModified
    d = rep(d, b'"dateModified": "2026-10-22"', b'"dateModified": "2026-12-21"', "noise: dateModified")

    if APPLY:
        save(p, d)
    print("A1 noise-guide done ->", p)


# ---------------------------------------------------------------- A2: INSTALLATION GUIDE (CRLF)
def install_guide():
    p = "panel-exhaust-fan-installation-guide.html"
    d = load(p)
    if b'rigid vs flexible duct comparison' in d:
        print("A2 install-guide: already applied, skip")
        return

    old = b'<li><strong>Duct connection.</strong> Push the duct fully onto the spigot and secure it. A duct that has slipped off inside a ceiling void is invisible and destroys the performance.</li>'
    new = ('<li><strong>Duct connection.</strong> Push the duct fully onto the spigot and secure it. '
           'A duct that has slipped off inside a ceiling void is invisible and destroys the performance. '
           'Use rigid duct for the main run and flexible duct only as a short, fully extended join at the '
           'fan to absorb vibration &mdash; a crushed or sagging flex run adds resistance and noise. '
           'Match the duct diameter to the outlet; see the '
           '<a href="/exhaust-fan-noise-levels-guide#rigid-vs-flex" style="color:#C0392B;font-weight:700;text-decoration:none;">rigid vs flexible duct comparison</a>.</li>')
    d = rep(d, old, crlf(new), "install: duct connection selection")

    # FAQ visible: append one item after the last existing h3/p (extracting properly)
    faq_old = ('<h3>Why is my exhaust fan not extracting properly after installation?</h3>\n'
               '  <p>The four usual causes are a stuck auto-shutter, a duct that has come off its spigot, '
               'a room with no path for make-up air to enter, and reversed rotation. Check those four '
               'before assuming the fan itself is faulty.</p>\n')
    faq_new = (faq_old +
               '  <h3>Rigid or flexible duct for a panel exhaust fan?</h3>\n'
               '  <p>Use rigid duct for the main run to the outside. Flexible duct belongs only as a short, '
               'fully extended connector at the fan spigot to absorb vibration; keep it short, pull it '
               'straight and seal the joint.</p>\n')
    d = rep(d, crlf(faq_old), crlf(faq_new), "install: 1 FAQ visible")

    # JSON-LD append one Question
    jl_old = 'before assuming the fan itself is faulty."}}]}</script>'
    jl_new = ('before assuming the fan itself is faulty."}},'
              '{"@type": "Question", "name": "Rigid or flexible duct for a panel exhaust fan?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Use rigid duct for the main run to the outside. Flexible duct belongs only as a short, fully extended connector at the fan spigot to absorb vibration; keep it short, pull it straight and seal the joint."}}'
              ']}</script>')
    d = rep(d, jl_old.encode("utf-8"), jl_new.encode("utf-8"), "install: 1 FAQ JSON-LD")

    d = rep(d, b'"dateModified": "2026-10-21"', b'"dateModified": "2026-12-21"', "install: dateModified")

    if APPLY:
        save(p, d)
    print("A2 install-guide done ->", p)


# ---------------------------------------------------------------- B: INDUSTRIAL FANS (LF)
def industrial():
    p = "industrial-exhaust-fans.html"
    d = load(p)
    if b'Sizing by Heat Load, Not Just Air Changes' in d:
        print("B industrial: already applied, skip")
        return

    # new section before PRODUCT RANGE tag
    anchor = b'  <span class="section-tag">PRODUCT RANGE</span>'
    section = """  <h2 class="sec">Sizing by Heat Load, Not Just Air Changes</h2>
  <p style="max-width:900px;margin-bottom:16px;">Air changes per hour manage odour, dust and humidity. Where a space has its own heat source &mdash; welding bays, motor rooms, sun-heated rooftops, crowded assembly floors &mdash; heat load decides the airflow, and ACH alone will undersize the fan. Size both ways and take the larger figure.</p>
  <p style="max-width:900px;margin-bottom:16px;">Our airflow guide publishes the heat-removal formula: <strong>CFM = (heat load in watts x 3.16) / temperature rise in C</strong>. The smaller the allowed temperature rise, the more air you need. Worked example (illustrative calculation using that formula, not a BAER measurement):</p>
  <table class="ptable" style="max-width:900px;margin-bottom:16px;">
    <tr><th>Heat load</th><th>Allowed temperature rise</th><th>Airflow needed</th></tr>
    <tr><td>10,000 W</td><td>5 &deg;C</td><td>6,320 CFM</td></tr>
    <tr><td>10,000 W</td><td>10 &deg;C</td><td>3,160 CFM</td></tr>
  </table>
  <p style="max-width:900px;margin-bottom:16px;">Add up the real sources first: welders, motors and transformers, old halogen or incandescent lighting, sun on a roof or west wall, occupants, and any process oven or dryer. If there is no meaningful internal heat source, the ACH table above is usually enough. If there is, use the heat-load result.</p>
  <p style="max-width:900px;margin-bottom:30px;">Extracted hot air needs a replacement path &mdash; without make-up air the room goes negative and the fan cannot move its rated volume; see the <a href="/makeup-air-negative-pressure-guide" style="color:#C0392B;font-weight:700;text-decoration:none;">make-up air guide</a>. Then allow for real duct losses (roughly 10&ndash;15% per 90&deg; bend, plus 20&ndash;30% headroom) as set out in the <a href="/exhaust-fan-airflow-calculation-guide" style="color:#C0392B;font-weight:700;text-decoration:none;">airflow calculation guide</a>. Wall shutter fans from 984 CFM at 6&Prime; to about 4,500 CFM at 12&Prime; can be combined to reach the target; confirm the final count with your HVAC engineer or send us the room dimensions.</p>

"""
    d = rep(d, anchor, lf(section) + anchor, "industrial: heat-load section")

    # FAQ visible: append 2 details before </div> of faqwrap (after spare-parts item)
    faq_old = ('      <details><summary>Do you supply spare parts and motors? <span>+</span></summary>'
               '<div class="fa">Yes, motors, blades and shutter assemblies can be shipped with a '
               'production order so you hold stock locally. Ask for a parts list with your quote.</div></details>\n')
    faq_new = (faq_old +
               '      <details><summary>Do I size a workshop fan by ACH or by heat load? <span>+</span></summary>'
               '<div class="fa">Use both and take the larger. ACH manages air quality (odour, dust, '
               'humidity); heat load manages temperature. If the bay has welding, motors or a hot roof, '
               'the heat-load figure governs.</div></details>\n'
               '      <details><summary>How much airflow do I need to remove 10 kW of heat? <span>+</span></summary>'
               '<div class="fa">Using CFM = (watts x 3.16) / temperature rise in C, 10,000 W needs about '
               '6,320 CFM at a 5 &deg;C rise or 3,160 CFM at a 10 &deg;C rise. That is an illustrative '
               'calculation &mdash; confirm the final figure with your HVAC engineer.</div></details>\n')
    d = rep(d, lf(faq_old), lf(faq_new), "industrial: 2 FAQ visible")

    # JSON-LD append 2 Questions (last one: spare parts)
    jl_old = 'Ask for a parts list with your quote."}}]}</script>'
    jl_new = ('Ask for a parts list with your quote."}},'
              '{"@type": "Question", "name": "Do I size a workshop fan by ACH or by heat load?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Use both and take the larger. ACH manages air quality (odour, dust, humidity); heat load manages temperature. If the bay has welding, motors or a hot roof, the heat-load figure governs."}},'
              '{"@type": "Question", "name": "How much airflow do I need to remove 10 kW of heat?", '
              '"acceptedAnswer": {"@type": "Answer", "text": "Using CFM = (watts x 3.16) / temperature rise in C, 10,000 W needs about 6,320 CFM at a 5 C rise or 3,160 CFM at a 10 C rise. That is an illustrative calculation - confirm the final figure with your HVAC engineer."}}'
              ']}</script>')
    d = rep(d, jl_old.encode("utf-8"), jl_new.encode("utf-8"), "industrial: 2 FAQ JSON-LD")

    d = rep(d, b'"dateModified": "2026-12-07"', b'"dateModified": "2026-12-21"', "industrial: dateModified")

    if APPLY:
        save(p, d)
    print("B industrial done ->", p)


if __name__ == "__main__":
    print("MODE:", "APPLY" if APPLY else "DRY-RUN")
    noise_guide()
    install_guide()
    industrial()
    print("ALL OK")
