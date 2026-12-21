#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Add a second real-photo figure to each of the 4 product pages.
Idempotent via marker, CRLF-safe. All images inspected visually before use.
"""
import sys, os
APPLY = "--apply" in sys.argv

# marker, anchor, figure html
PLAN = {
    "product-ceiling-mount-fan.html": {
        "marker": 'id="gallery-ceiling-rear"',
        "anchor": '  <h2 class="sec">Where It Works Best</h2>',
        "fig": '''<figure id="gallery-ceiling-rear" style="margin:22px 0;text-align:center"><img src="/images/baer-ceiling-fan-duct-rear.webp" alt="Rear view of a BAER ceiling exhaust fan showing the duct connection" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Rear duct connection of the ceiling mount series.</figcaption></figure>

''',
    },
    "product-silent-bathroom-fan.html": {
        "marker": 'id="gallery-bathroom-build"',
        "anchor": '  <h2 class="sec">Where It Works Best</h2>',
        "fig": '''<figure id="gallery-bathroom-build" style="margin:22px 0;text-align:center"><img src="/assets/images/og-silent-bathroom-assembly.webp" alt="BAER workers assembling silent bathroom exhaust fans on the production bench" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Silent bathroom fans on the BAER assembly line.</figcaption></figure>

''',
    },
    "product-silent-cabinet-fan.html": {
        "marker": 'id="gallery-cabinet-impeller"',
        "anchor": '  <h2 class="sec">Where It Works Best</h2>',
        "fig": '''<figure id="gallery-cabinet-impeller" style="margin:22px 0;text-align:center"><img src="/images/inline-impellers.webp" alt="Mixed flow impellers used in BAER inline and cabinet fans" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">Mixed flow impellers — the core of the silent cabinet series.</figcaption></figure>

''',
    },
    "product-6inch-984cfm.html": {
        "marker": 'id="gallery-shutter-closed"',
        "anchor": '  <h2 class="sec">Where It Works Best</h2>',
        "fig": '''<figure id="gallery-shutter-closed" style="margin:22px 0;text-align:center"><img src="/images/shutter-closed.webp" alt="BAER wall shutter fan with the automatic shutter in the closed position" loading="lazy" style="max-width:100%;height:auto"><figcaption style="font-size:13px;color:#64748b">The gravity shutter closes when the fan stops, blocking back-draught.</figcaption></figure>

''',
    },
}

for fname, cfg in PLAN.items():
    raw = open(fname, "rb").read()
    norm = raw.decode("utf-8").replace("\r\n", "\n")
    if cfg["marker"] in norm:
        print(fname, "ALREADY_APPLIED"); continue
    cnt = norm.count(cfg["anchor"])
    print(fname, "anchor", cnt, "CRLF", raw.count(b"\r\n"), "LF", raw.count(b"\n"))
    if cnt != 1:
        print("   ANCHOR_MISS skip"); continue
    if APPLY:
        out = norm.replace(cfg["anchor"], cfg["fig"] + cfg["anchor"], 1).replace("\n", "\r\n")
        open(fname, "wb").write(out.encode("utf-8"))
        d = open(fname, "rb").read()
        print("   APPLIED CRLF", d.count(b"\r\n"), "LF", d.count(b"\n"))
    else:
        print("   DRY_RUN OK")
