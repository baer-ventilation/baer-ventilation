#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Enrich the 4 thinnest product pages with real search-demand topics + local images.

Topics come from verified Bing query families (whole-site queries, NOT attributed
to these pages) and on-site real figures only. Images are all existing local
files. CRLF-safe, idempotent via per-page marker.
"""
import sys, os

APPLY = "--apply" in sys.argv

PLAN = {
    "product-ceiling-mount-fan.html": {
        "marker": 'id="ceiling-mounted-vs-wall"',
        # insert before "Why Buyers Choose This Series" h2
        "anchor": '  <span class="section-tag">PRODUCT FEATURES</span>',
        "section": '''<h2 class="sec" id="ceiling-mounted-vs-wall">Ceiling Mounted or Wall Mounted? A Buyer's Decision Table</h2>
<p>Searchers comparing ceiling mounted and wall mounted exhaust fans are usually solving the same problem: where the air leaves the room. The two mounts move the same fan, but they change ducting, noise at the occupant, and where you can put the grille. Use this table before you lock the specification.</p>
<div class="table-scroll">
<table class="compare-table">
<thead><tr><th>Decision point</th><th>Ceiling mounted</th><th>Wall mounted</th></tr></thead>
<tbody>
<tr><td>Duct run</td><td>Short vertical run into the ceiling plenum or a ceiling duct</td><td>Direct through the wall; no vertical rise</td></tr>
<tr><td>Noise at the occupant</td><td>Usually quieter in the room — motor sits above the occupied zone</td><td>Grille is at ear height; specify a lower dB(A) model</td></tr>
<tr><td>Typical room</td><td>Bathroom, utility room, kitchen with a ceiling duct</td><td>External wall with a short run to outside</td></tr>
<tr><td>BAER sizes in this series</td><td>100 / 150 / 200 mm, 80&ndash;350 m&sup3;/h (47&ndash;206 CFM)</td><td>See the <a href="/product-klt-10b">KLT wall series</a> for shutter wall mounts</td></tr>
</tbody>
</table>
</div>
<figure style="margin:22px 0;text-align:center"><img src="/images/baer-white-ceiling-exhaust-fan.webp" alt="BAER white ceiling mounted exhaust fan installed in a ceiling grid" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Ceiling grid installation — the motor sits above the occupied zone.</figcaption></figure>
<p>Still choosing between the two mounts? The <a href="/ceiling-vs-window-fan">ceiling vs window exhaust fan guide</a> compares airflow, installation effort and cost in one place. For sizing by room volume, see the <a href="/exhaust-fan-airflow-calculation-guide">airflow calculation guide</a>.</p>

''',
    },
    "product-silent-bathroom-fan.html": {
        "marker": 'id="bathroom-sones-sizing"',
        "anchor": '  <span class="section-tag">PRODUCT FEATURES</span>',
        "section": '''<h2 class="sec" id="bathroom-sones-sizing">Bathroom Fan Sones and the 8-ACH Rule</h2>
<p>Two questions dominate bathroom fan enquiries: how quiet is it, and how much airflow does the room need. North American catalogues quote loudness in sones; most other markets use dB(A). This series is specified at &le;28 dB(A) (&le;26 dB(A) on the pull-cord model), with 50&ndash;220 m&sup3;/h (29&ndash;129 CFM) across the range.</p>
<div class="table-scroll">
<table class="compare-table">
<thead><tr><th>Rating</th><th>What it means</th><th>BAER reference</th></tr></thead>
<tbody>
<tr><td>1 sone</td><td>Defined as 40 dB at 1 kHz — roughly a quiet refrigerator; the sone scale doubles every ~10 dB</td><td>&le;26 dB(A) pull-cord model suits a quiet bathroom</td></tr>
<tr><td>1.0&ndash;1.5 sones</td><td>Typical builder-grade bathroom unit</td><td>Standard silent bathroom configuration</td></tr>
<tr><td>&gt;2.0 sones</td><td>Audibly loud in a small room</td><td>Avoid for bedrooms and hotel bathrooms</td></tr>
</tbody>
</table>
</div>
<figure style="margin:22px 0;text-align:center"><img src="/assets/images/baer-bathroom-fan-installs.webp" alt="BAER silent bathroom exhaust fan installations in residential bathrooms" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Bathroom installations — ceiling, wall and window configurations.</figcaption></figure>
<p><b>Sizing:</b> the common bathroom rule is 8 air changes per hour (8 ACH). Measure the room length, width and height, multiply for volume, then divide by the fan's m&sup3;/h figure to compare against the target. A worked example and a room-size CFM table are in the <a href="/bathroom-exhaust-fan-cfm-guide">bathroom exhaust fan CFM guide</a>; for the full sone-to-dB conversion and why 0.5 sones reads as a soft hum, see the <a href="/exhaust-fan-noise-levels-guide">noise levels guide</a>.</p>

''',
    },
    "product-silent-cabinet-fan.html": {
        "marker": 'id="inline-vs-axial-cabinet"',
        "anchor": '  <span class="section-tag">PRODUCT FEATURES</span>',
        "section": '''<h2 class="sec" id="inline-vs-axial-cabinet">Inline, Axial or Mixed Flow — Which Fan Fits a Cabinet?</h2>
<p>"Inline fan", "axial fan" and "mixed flow" are three names buyers use for different airflow paths. A cabinet or closet has a narrow duct run and a tight noise budget, so the distinction changes both the airflow you get and how loud the unit is at the desk.</p>
<div class="table-scroll">
<table class="compare-table">
<thead><tr><th>Type</th><th>Air path</th><th>Fits a cabinet?</th></tr></thead>
<tbody>
<tr><td>Axial</td><td>Air moves parallel to the shaft; high airflow, low pressure capability</td><td>Free-air or very short duct only</td></tr>
<tr><td>Inline / mixed flow</td><td>Air enters axially and leaves with a radial component; handles duct resistance better</td><td>Yes — the standard choice for ducted cabinets and server rooms</td></tr>
<tr><td>BAER silent cabinet series</td><td>DC brushless inline, 100 / 125 / 150 mm, 80&ndash;450 m&sup3;/h (47&ndash;265 CFM), &le;18 dB(A)</td><td>Built for cabinet, studio, bedroom and server room duty</td></tr>
</tbody>
</table>
</div>
<figure style="margin:22px 0;text-align:center"><img src="/images/baer-inline-fan-cutaway.webp" alt="Cutaway of a BAER inline duct fan showing the mixed flow impeller" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Inline / mixed flow impeller — ducted duty with a lower noise floor.</figcaption></figure>
<p>The head-to-head comparison, including where each type loses airflow against static pressure, is in the <a href="/inline-duct-fan-vs-axial-fan">inline duct fan vs axial fan guide</a>. For the full inline range and speed control options, see <a href="/product-inline-duct-fan">inline duct fans</a>.</p>

''',
    },
    "product-6inch-984cfm.html": {
        "marker": 'id="six-inch-sizing"',
        "anchor": '  <span class="section-tag">PRODUCT FEATURES</span>',
        "section": '''<h2 class="sec" id="six-inch-sizing">What "6 Inch" and "984 CFM" Actually Mean</h2>
<p>Buyers searching for a 6 inch exhaust fan are usually mixing two naming systems. Six inches is the nominal fan diameter — <b>6 inch = 150 mm</b>. The 984 CFM figure is the free-delivery airflow of this wall shutter model (1,670 m&sup3;/h); it is not the airflow you get against a loaded filter or a long duct.</p>
<div class="table-scroll">
<table class="compare-table">
<thead><tr><th>Specification</th><th>This series</th><th>Note</th></tr></thead>
<tbody>
<tr><td>Nominal diameter</td><td>6 inch (150 mm); 8" / 10" / 12" optional</td><td>Measure the opening, not the outer frame</td></tr>
<tr><td>Free-delivery airflow</td><td>984 CFM / 1,670 m&sup3;/h</td><td>At approximately zero static pressure</td></tr>
<tr><td>Static pressure</td><td>Up to 180 Pa</td><td>Shut-off ceiling, not a duty point</td></tr>
<tr><td>Noise</td><td>&le;62 dB(A)</td><td>High-airflow industrial duty, not a quiet room fan</td></tr>
</tbody>
</table>
</div>
<figure style="margin:22px 0;text-align:center"><img src="/images/baer-shutter-fan-side.webp" alt="BAER 6 inch wall shutter exhaust fan shown from the side" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Wall shutter fan — the shutter opens under airflow and closes when the fan stops.</figcaption></figure>
<p>For how the shutter works and which side it should face, see <a href="/exhaust-fan-shutter-types">exhaust fan shutter types</a>. To pick a size from a required airflow rather than a nominal diameter, use the <a href="/exhaust-fan-sizes-guide">fan size quick-reference</a> or the <a href="/exhaust-fan-airflow-calculation-guide">airflow calculation guide</a>.</p>

''',
    },
}


def main():
    for fname, cfg in PLAN.items():
        path = fname
        if not os.path.exists(path):
            print(fname, "FILE MISSING"); continue
        raw = open(path, "rb").read()
        text = raw.decode("utf-8")
        norm = text.replace("\r\n", "\n")
        crlf, lf = raw.count(b"\r\n"), raw.count(b"\n")
        if cfg["marker"] in norm:
            print(fname, "ALREADY_APPLIED | CRLF", crlf, "LF", lf); continue
        cnt = norm.count(cfg["anchor"])
        print(fname, "anchor:", cnt, "| CRLF", crlf, "LF", lf, "| images:",
              [s for s in ['/images/' in cfg['section'], '/assets/' in cfg['section']] if s])
        if cnt != 1:
            print("   ANCHOR_MISS skip"); continue
        if APPLY:
            out = norm.replace(cfg["anchor"], cfg["section"] + cfg["anchor"], 1).replace("\n", "\r\n")
            open(path, "wb").write(out.encode("utf-8"))
            d = open(path, "rb").read()
            print("   APPLIED bytes", len(d), "CRLF", d.count(b"\r\n"), "LF", d.count(b"\n"),
                  "marker", d.decode("utf-8").count(cfg["marker"]))
        else:
            print("   DRY_RUN OK section chars", len(cfg["section"]))


if __name__ == "__main__":
    main()
