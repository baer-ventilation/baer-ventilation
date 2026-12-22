"""Land P1 FAQ pool (8 questions) onto 5 existing pages. Byte-safe CRLF, idempotent.

Run: python _tools/land_faq_pool_1222.py        # dry-run
     python _tools/land_faq_pool_1222.py --apply
"""
import json
import os
import re
import sys

APPLY = "--apply" in sys.argv
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def crlf(s):
    return s.replace("\r\n", "\n").replace("\n", "\r\n")


def load(name):
    """Normalise to LF in memory; save() writes CRLF back."""
    with open(os.path.join(ROOT, name), "r", encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def save(name, data):
    with open(os.path.join(ROOT, name), "wb") as f:
        f.write(crlf(data).encode("utf-8"))


def rep(data, old, new, label):
    n = data.count(old)
    print(f"  {label}: {n}")
    if n != 1:
        raise RuntimeError(f"{ABORT} {label}: expected 1, got {n}")
    return data.replace(old, new, 1) if APPLY else data


def qobj(name, answer):
    return {"@type": "Question", "name": name,
            "acceptedAnswer": {"@type": "Answer", "text": answer}}


def add_jsonld(data, questions, label):
    """Append Question objects to the FAQPage script only."""
    matches = list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', data, re.S))
    faq = [(m.start(1), m.end(1), m.group(1)) for m in matches if '"FAQPage"' in m.group(1)]
    if len(faq) != 1:
        raise RuntimeError(f"{label}: FAQPage scripts = {len(faq)}")
    s, e, body = faq[0]
    existing = [x["name"] for x in questions if x["name"] in body]
    if existing:
        print(f"  {label} JSON-LD: already present ({len(existing)}) -> skip")
        return data
    print(f"  {label} JSON-LD: append {len(questions)} Question(s)")
    if not APPLY:
        return data
    stripped = body.rstrip()
    if stripped.endswith("}]}"):
        idx = body.rfind("}]}")
        addition = "," + ",".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in questions)
        newbody = body[:idx + 1] + addition + body[idx + 1:]
    else:
        anchor = "    }\n  ]\n}"
        if body.count(anchor) != 1:
            raise RuntimeError(f"{label}: multiline FAQ anchor count {body.count(anchor)}")
        blocks = []
        for x in questions:
            pretty = json.dumps(x, ensure_ascii=False, indent=2).replace("\n", "\n    ")
            blocks.append("    " + pretty)
        newbody = body.replace(anchor, "    },\n" + ",\n".join(blocks) + "\n  ]\n}", 1)
    # validate before writing
    json.loads(newbody)
    return data[:s] + newbody + data[e:]


ABORT = "[DRY]" if not APPLY else "[APPLY]"
print("=" * 12, ABORT, "=" * 12)

# ---------------------------------------------------------------- 1. inline guide (h3 FAQ)
p = "inline-duct-fans.html"
d = load(p)
qs = [
    qobj("Do inline duct fans run all the time?",
         "Not necessarily. Where control is needed, add a humidity sensor, timer or thermostat so the fan runs only when required. For applications that run for long hours, size against duct static pressure: a mixed-flow inline holds airflow to roughly 30-50 Pa, while a weak axial booster stalls under resistance."),
    qobj("Where should a duct booster fan be installed?",
         "Choose a straight section of duct, away from an immediate elbow. The arrow on the fan body must point the way you want air to leave the room. Fit the fan as close to the exit grille as practical so it pulls rather than pushes against the rest of the run."),
]
anchor = "  <h2>Inline Duct Fan Buying Checklist</h2>"
vis = ("  <h3>Do inline duct fans run all the time?</h3>\n"
       "  <p>Not necessarily. Where control is needed, add a humidity sensor, timer or thermostat so the fan runs only when required. For applications that run for long hours, size against duct static pressure: a mixed-flow inline holds airflow to roughly 30-50 Pa, while a weak axial booster stalls under resistance.</p>\n"
       "  <h3>Where should a duct booster fan be installed?</h3>\n"
       "  <p>Choose a straight section of duct, away from an immediate elbow. The arrow on the fan body must point the way you want air to leave the room. Fit the fan as close to the exit grille as practical so it pulls rather than pushes against the rest of the run.</p>\n\n")
if "Do inline duct fans run all the time?" not in d:
    d = rep(d, anchor, vis + anchor, "inline: 2 FAQ visible")
else:
    print("  inline: 2 FAQ visible already present -> skip")
d = add_jsonld(d, qs, "inline")
if APPLY:
    save(p, d)

# ---------------------------------------------------------------- 2. installation guide (h3 FAQ)
p = "panel-exhaust-fan-installation-guide.html"
d = load(p)
qs = [qobj("What is a common mistake in ductwork installation?",
          "The four usual causes of weak extraction are a stuck auto-shutter, a duct that has slipped off its spigot, a room with no path for make-up air, and reversed rotation. Check those before blaming the fan. For the duct itself, use rigid for the main run and flexible only as a short, fully extended connector at the fan - a crushed or sagging flex run adds resistance and noise.")]
anchor = "<h2>Related Guides</h2>"
vis = ("  <h3>What is a common mistake in ductwork installation?</h3>\n"
       "  <p>The four usual causes of weak extraction are a stuck auto-shutter, a duct that has slipped off its spigot, a room with no path for make-up air, and reversed rotation. Check those before blaming the fan. For the duct itself, use rigid for the main run and flexible only as a short, fully extended connector at the fan - a crushed or sagging flex run adds resistance and noise.</p>\n\n")
if "What is a common mistake in ductwork installation?" not in d:
    d = rep(d, anchor, vis + anchor, "install: 1 FAQ visible")
else:
    print("  install: 1 FAQ visible already present -> skip")
d = add_jsonld(d, qs, "install")
if APPLY:
    save(p, d)

# ---------------------------------------------------------------- 3. airflow guide (inline details, class fa)
p = "exhaust-fan-airflow-calculation-guide.html"
d = load(p)
ans = ("Start with room volume x ACH for base airflow, then allow 10-20% for duct resistance and aging. "
       "Static pressure comes from duct length, bends, grilles and filters, so check the fan at the actual duty point rather than by free-air airflow alone - a mixed-flow inline holds airflow to about 30-50 Pa, while a weak axial booster collapses under resistance.")
qs = [qobj("How to calculate CFM based on static pressure?", ans)]
anchor = "process heat with our engineers.</div></details>\n  </div>"
vis = ("process heat with our engineers.</div></details><details><summary>How to calculate CFM based on static pressure? <span>+</span></summary>"
       "<div class=\"fa\">" + ans + "</div></details>\n  </div>")
if "How to calculate CFM based on static pressure?" not in d:
    d = rep(d, anchor, vis, "airflow: 1 FAQ visible")
else:
    print("  airflow: 1 FAQ visible already present -> skip")
d = add_jsonld(d, qs, "airflow")
if APPLY:
    save(p, d)

# ---------------------------------------------------------------- 4. noise guide (multiline details, class ans)
p = "exhaust-fan-noise-levels-guide.html"
d = load(p)
ans1 = ("Use rigid duct for the main run and keep flexible duct to a short, fully extended vibration connector at the fan spigot - a long, sagging or compressed flex run adds resistance and turbulence. "
        "Size the fan so it is not forced to run flat out, prefer an in-duct mixed-flow unit over an exposed wall fan because the duct absorbs sound, and note that EC motors run quieter and cooler than basic AC motors.")
ans2 = ("Noise is quoted in dB(A) - decibels A-weighted to match human hearing - or, in North America, in sones. "
        "A change of about 10 dB is perceived as roughly a doubling or halving of loudness. One sone is defined as 40 dB at 1 kHz, and dB(A) is about 40 + 10 x log2(sones) as a working datasheet conversion. "
        "BAER publishes a measured noise rating for every model and can send the test report on request.")
qs = [qobj("How to make an exhaust fan quieter?", ans1), qobj("How to measure fan noise?", ans2)]
anchor = ("      <div class=\"ans\">Yes. Use a proper transition coupling, keep the flex short and fully extended, and seal the joint so air does not leak at the join.</div>\n"
          "    </details>\n  </div>")
vis = ("      <div class=\"ans\">Yes. Use a proper transition coupling, keep the flex short and fully extended, and seal the joint so air does not leak at the join.</div>\n"
       "    </details>\n"
       "    <details>\n      <summary>How to make an exhaust fan quieter? <span class=\"icon\">\uFF0B</span></summary>\n      <div class=\"ans\">" + ans1 + "</div>\n    </details>\n"
       "    <details>\n      <summary>How to measure fan noise? <span class=\"icon\">\uFF0B</span></summary>\n      <div class=\"ans\">" + ans2 + "</div>\n    </details>\n  </div>")
if "How to make an exhaust fan quieter?" not in d:
    d = rep(d, anchor, vis, "noise: 2 FAQ visible")
else:
    print("  noise: 2 FAQ visible already present -> skip")
d = add_jsonld(d, qs, "noise")
if APPLY:
    save(p, d)

# ---------------------------------------------------------------- 5. product page (inline details, class fa)
p = "product-inline-duct-fan.html"
d = load(p)
ans1 = ("Yes, when the type matches the duct run. An axial booster suits a short, straight, low-pressure duct; a mixed-flow unit combines the compact axial form with centrifugal pressure capability for ductwork, filters and bends. "
        "The BXF range runs from 290 m&sup3;/h at 150 Pa (BXF-100) to 2,200 m&sup3;/h at 693 Pa (BXF-315) - select by the individual model row, not the series maximum.")
ans2 = ("The fan sits inside the duct and the motor drives an impeller that accelerates air straight along the run. "
        "In a mixed-flow unit the impeller combines axial and centrifugal characteristics, so the compact inline body keeps moving air against duct pressure. "
        "Because the body is inside the duct, the duct itself absorbs most of the sound.")
qs = [
    qobj("Do inline duct booster fans work?",
         "Yes, when the type matches the duct run. An axial booster suits a short, straight, low-pressure duct; a mixed-flow unit combines the compact axial form with centrifugal pressure capability for ductwork, filters and bends. The BXF range runs from 290 m3/h at 150 Pa (BXF-100) to 2,200 m3/h at 693 Pa (BXF-315) - select by the individual model row, not the series maximum."),
    qobj("How do inline exhaust fans work?", ans2),
]
anchor = "</div></details>\n  </div>\n\n  <div class=\"ctabox\">"
vis = ("</div></details><details><summary>Do inline duct booster fans work? <span>+</span></summary><div class=\"fa\">" + ans1 + "</div></details>"
       "<details><summary>How do inline exhaust fans work? <span>+</span></summary><div class=\"fa\">" + ans2 + "</div></details>\n  </div>\n\n  <div class=\"ctabox\">")
if "Do inline duct booster fans work?" not in d:
    d = rep(d, anchor, vis, "product: 2 FAQ visible")
else:
    print("  product: 2 FAQ visible already present -> skip")
d = add_jsonld(d, qs, "product")
if APPLY:
    save(p, d)

print("=" * 12, ABORT, "END", "=" * 12)
