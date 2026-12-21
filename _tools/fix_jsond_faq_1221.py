# -*- coding: utf-8 -*-
"""Fix missing Question-object closing brace in 3 appended FAQ JSON-LD blocks."""
import os
import sys

APPLY = "--apply" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep

FIXES = [
    ("exhaust-fan-noise-levels-guide.html",
     'hotel guest bathrooms."},{"@type": "Question", "name": "Rigid or flexible duct for an exhaust fan?"',
     'hotel guest bathrooms."}},{"@type": "Question", "name": "Rigid or flexible duct for an exhaust fan?"'),
    ("panel-exhaust-fan-installation-guide.html",
     'faulty."},{"@type": "Question", "name": "Rigid or flexible duct for a panel exhaust fan?"',
     'faulty."}},{"@type": "Question", "name": "Rigid or flexible duct for a panel exhaust fan?"'),
    ("industrial-exhaust-fans.html",
     'quote."},{"@type": "Question", "name": "Do I size a workshop fan by ACH or by heat load?"',
     'quote."}},{"@type": "Question", "name": "Do I size a workshop fan by ACH or by heat load?"'),
]

print("MODE:", "APPLY" if APPLY else "DRY")
for fn, old, new in FIXES:
    path = ROOT + fn
    data = open(path, "rb").read()
    o, n = old.encode("utf-8"), new.encode("utf-8")
    cnt = data.count(o)
    print(fn, "found", cnt)
    if cnt != 1:
        raise SystemExit("ABORT: expected 1")
    if APPLY:
        open(path, "wb").write(data.replace(o, n, 1))
print("DONE")
