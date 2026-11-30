# -*- coding: utf-8 -*-
"""Remove corrosion-resistant product claims (no such BAER solution).

Found during the 11-30 self-check on four existing pages. Replaces capability
claims with an honest 'no marine package / maintenance plan' position, and
brings the Yemen meta description into the 130-165 char gate.
Usage: python _tools/fix_corrosion_claims_1130.py [--apply]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

OLD_DESC = ("Exhaust fan supplier for Yemen: climate-zone spec, 180-250V motors, "
            "corrosion build, clearance docs, 5 FAQs")
NEW_DESC = ("Factory-direct exhaust fan supplier for Yemen: climate-zone selection, "
            "180-250V motors, coastal duty caveats, clearance documents and five FAQs.")

RULES = {
    "exhaust-fans.html": [
        (", and corrosion-resistant coatings for coastal sites",
         ". BAER does not offer a marine corrosion package — coastal sites need a maintenance plan"),
    ],
    "qatar-exhaust-fan-supplier.html": [
        ("Yes. Our Qatar-bound models use high-temperature-rated motors with sealed bearings and corrosion-resistant finishes for humid, coastal installations.",
         "Our Qatar-bound models use high-temperature-rated motors with sealed bearings. BAER does not offer a marine corrosion package; for humid coastal sites agree a cleaning and maintenance plan before ordering."),
        ("a motor that tolerates high ambient temperatures, and corrosion-resistant finishes for humid, salt-adjacent installations. BAER supplies fans built to these conditions factory-direct",
         "a motor that tolerates high ambient temperatures and sealed bearings for dusty sites. BAER does not offer a marine corrosion package; coastal installations need a documented maintenance plan. Fans are supplied factory-direct"),
        ("also specify high-temperature motor protection, sealed bearings and corrosion-resistant finishes before checking",
         "also specify high-temperature motor protection and sealed bearings, and agree a salt-exposure maintenance plan, before checking"),
    ],
    "uae-exhaust-fan-supplier.html": [
        ("salt-laden air requiring corrosion-resistant finishes",
         "salt-laden air requiring a documented cleaning plan (no marine corrosion package)"),
    ],
    "yemen-exhaust-fan-supplier.html": [
        (OLD_DESC, NEW_DESC),
        ("Do you supply corrosion-resistant fans for coastal Yemen?",
         "Do you supply corrosion-resistant fans for coastal Yemen?"),  # keep question, change answer below
        ("Yes. For Aden, Hodeidah and Mukalla we recommend a corrosion-resistant coating on housing and impeller with stainless fasteners, because salt-laden air degrades standard painted steel within two to three years.",
         "No. BAER does not offer a dedicated corrosion-resistant build. For Aden, Hodeidah and Mukalla use standard painted steel with a documented cleaning schedule, or source a specialist marine fan where the project requires one. Salt-laden air degrades standard paint, so plan inspection and replacement."),
        ("<strong>Corrosion-resistant coating</strong> on housing and impeller, stainless fasteners, IPX5 where exposed. Standard painted steel will rust through in 2–3 years here",
         "No dedicated marine package. Standard painted steel with a documented cleaning schedule; IPX5 where exposed. Plan inspection and replacement in salt-laden air"),
        ("Same as Red Sea coast; add stainless or powder-coated grilles and check shutter mechanisms more often",
         "Same as Red Sea coast; check grilles and shutter mechanisms more often"),
        ("and it is routinely under-specified. If your project is within 5 km of the sea, tell us at enquiry stage and we will quote the corrosion-resistant build — the cost difference is small compared with replacing failed units in year two.",
         "and it is routinely under-specified. If your project is within 5 km of the sea, tell us at enquiry stage. BAER does not quote a corrosion-resistant build; we will flag the coastal duty so you can decide between a maintenance plan and a specialist marine fan."),
    ],
}

for fn, rules in RULES.items():
    p = os.path.join(ROOT, fn)
    s = open(p, "rb").read().decode("utf-8")
    for old, new in rules:
        n = s.count(old)
        if old == new:
            print("  [KEEP] %-42s question wording unchanged (%d)" % (fn[:42], n))
            continue
        print("  [%s] %-42s hits=%d -> %s" % ("EDIT" if n else "MISS", fn[:42], n, new[:55]))
        if n and APPLY:
            s = s.replace(old, new)
    if APPLY:
        nl = b"\r\n" if open(p, "rb").read().count(b"\r\n") > s.count("\n") / 2 else b"\n"
        open(p, "wb").write(s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8") if nl == b"\r\n" else s.encode("utf-8"))

print("APPLY" if APPLY else "DRY-RUN")
