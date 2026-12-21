#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-21 P1内链：airflow 页补 → noise 指南链接，与 noise→airflow 形成双向闭环。CRLF字节级，幂等。"""
PATH = r"D:/WorkBuddy/2026-10-08-15-46-08/site/exhaust-fan-airflow-calculation-guide.html"

old = ('<strong>Selection rule:</strong> calculate the room airflow first, divide by the loss factor for your '
       'installation, then pick the model whose rated airflow <em>at your static pressure</em> still clears that number. '
       'If the only model that clears it is a much louder one, revisit the duct layout instead of accepting the noise.')
new = ('<strong>Selection rule:</strong> calculate the room airflow first, divide by the loss factor for your '
       'installation, then pick the model whose rated airflow <em>at your static pressure</em> still clears that number. '
       'If the only model that clears it is a much louder one, revisit the duct layout instead of accepting the noise — '
       'the <a href="/exhaust-fan-noise-levels-guide" style="color:#C0392B;font-weight:700;">noise levels guide</a> '
       'explains how to read dB(A) and sones figures before you choose.')

raw = open(PATH, "rb").read()
text = raw.decode("utf-8")
cnt = text.count(old)
already = "the <a href=\"/exhaust-fan-noise-levels-guide\" style=\"color:#C0392B;font-weight:700;\">noise levels guide</a> explains" in text
print("anchor count:", cnt, "already applied:", already)
if already:
    print("SKIP - already applied")
elif cnt == 1:
    text = text.replace(old, new, 1)
    out = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    open(PATH, "wb").write(out)
    print("APPLIED; CRLF:", out.count(b"\r\n"), "LF:", out.count(b"\n"))
else:
    print("ABORT - anchor not unique")
