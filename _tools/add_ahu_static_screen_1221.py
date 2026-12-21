#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Add an AHU / high-static screening section to the performance curve guide.

CRLF-safe, idempotent, marker-guarded. Uses only BXF figures already published
on the page (free-delivery airflow + shut-off pressure); no invented duty-point
airflow numbers.
"""
import sys

PATH = "exhaust-fan-performance-curve-guide.html"
MARKER = '<h2 id="ahu-static-screen">'
ANCHOR = '<h2 id="field-symptoms">Three field symptoms and what they mean on the curve</h2>'

SECTION = '''<h2 id="ahu-static-screen">AHU and High-Static Duty: Screen by Shut-Off Pressure First</h2>
<p>An air handling unit is a harder duty than a simple wall or window extract. Filters, heating or cooling coils, silencers and dampers all sit in the same air path, so the external static pressure is usually far higher than a bare duct run. What matters is the airflow at that resistance — not the free-delivery figure printed at the top of a catalogue table.</p>
<div class="table-scroll">
<table class="compare-table">
<thead><tr><th>Model</th><th>Duct size</th><th>Shut-off pressure (Pa)</th><th>Free-delivery airflow (m&sup3;/h)</th><th>Screening hint (shut-off only)</th></tr></thead>
<tbody>
<tr><td>BXF-100</td><td>&Phi;100 mm</td><td>150</td><td>290</td><td>Short duct, clean-filter duty</td></tr>
<tr><td>BXF-125</td><td>&Phi;125 mm</td><td>180</td><td>420</td><td>Light commercial AHU with a single filter</td></tr>
<tr><td>BXF-150</td><td>&Phi;150 mm</td><td>300</td><td>620</td><td>Small AHU with filter and short duct</td></tr>
<tr><td>BXF-200</td><td>&Phi;200 mm</td><td>380</td><td>1,200</td><td>Medium AHU with filter and coil</td></tr>
<tr><td>BXF-250</td><td>&Phi;250 mm</td><td>488</td><td>1,800</td><td>Larger AHU with coil and silencer</td></tr>
<tr><td>BXF-315</td><td>&Phi;315 mm</td><td>693</td><td>2,200</td><td>High-static AHU or long duct runs</td></tr>
</tbody>
</table>
</div>
<p><b>How to use this table.</b> Shut-off pressure is the ceiling the fan can develop, not a duty point. Shortlist a model whose shut-off value sits clearly above your calculated system resistance, then ask for its airflow and dB(A) at that exact static pressure before approving the selection. A fan working close to its shut-off point moves very little air; a fan chosen on free-delivery airflow alone will fall well short of the catalogue figure once a loaded filter is in the path. The hints above are screening guidance from the shut-off value only, not a performance promise at any stated airflow.</p>
<ul>
<li><b>Filter loading moves the duty point.</b> A clean filter and a loaded filter are two different system curves. Size for the loaded condition, not the as-installed clean one.</li>
<li><b>Resistance rises roughly with the square of airflow.</b> Coils, silencers and long duct runs all become expensive as airflow climbs — doubling airflow roughly quadruples duct loss. Re-check the curve after any duct change.</li>
<li><b>Never pair the two catalogue ends.</b> Quoting BXF-150 as "620 m&sup3;/h at 300 Pa" describes two different operating points. Ask for a matched airflow and noise pair at one stated static pressure.</li>
</ul>
<p>For the resistance calculation behind this screen, see the <a href="/exhaust-fan-airflow-calculation-guide">exhaust fan airflow calculation guide</a>; to turn a target airflow into a duct size, use the <a href="/exhaust-fan-sizes-guide">fan size quick-reference</a>.</p>

'''


def main():
    apply = "--apply" in sys.argv
    raw = open(PATH, "rb").read()
    text = raw.decode("utf-8")
    norm = text.replace("\r\n", "\n")
    crlf = raw.count(b"\r\n")
    lf = raw.count(b"\n")

    if MARKER in norm:
        print("ALREADY_APPLIED marker present; no change")
        return
    cnt = norm.count(ANCHOR)
    print("anchor count:", cnt, "| CRLF", crlf, "LF", lf)
    if cnt != 1:
        print("ANCHOR_MISS abort")
        return
    if not apply:
        print("DRY_RUN OK: would insert %d chars before field-symptoms h2" % len(SECTION))
        print("preview head:", SECTION[:120].replace("\n", " "))
        return

    out = norm.replace(ANCHOR, SECTION + ANCHOR, 1).replace("\n", "\r\n")
    open(PATH, "wb").write(out.encode("utf-8"))
    d = open(PATH, "rb").read()
    print("APPLIED | new bytes", len(d), "| CRLF", d.count(b"\r\n"), "LF", d.count(b"\n"))
    print("marker count:", d.decode("utf-8").count(MARKER))


if __name__ == "__main__":
    main()
