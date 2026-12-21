#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-21 P2：contact 表单加"How did you hear about us?"自报字段，补 last-click 归因盲区。CRLF字节级，幂等。"""
PATH = r"D:/WorkBuddy/2026-10-08-15-46-08/site/contact/index.html"

# 插在 quantity 行之后、requirements 行之前
anchor = '''    <label for="inq-quantity" style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;">Estimated Quantity</label><input type="text" id="inq-quantity" name="quantity" class="form-input" placeholder="Estimated Quantity">
  </div>
  <div class="form-row">'''

addition = '''    <label for="inq-quantity" style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;">Estimated Quantity</label><input type="text" id="inq-quantity" name="quantity" class="form-input" placeholder="Estimated Quantity">
  </div>
  <div class="form-row">
    <label for="inq-source" style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;">How did you hear about us?</label><select id="inq-source" name="source_known" class="form-input">
      <option value="">How did you hear about us? (optional)</option>
      <option value="Google">Google search</option>
      <option value="Bing">Bing search</option>
      <option value="Facebook">Facebook</option>
      <option value="LinkedIn">LinkedIn</option>
      <option value="Instagram">Instagram</option>
      <option value="YouTube">YouTube</option>
      <option value="ChatGPT">ChatGPT / AI assistant</option>
      <option value="Directory">B2B directory (Made-in-China, TradeWheel, etc.)</option>
      <option value="Trade show">Trade show / exhibition</option>
      <option value="Referral">Referral from a colleague or partner</option>
      <option value="Other">Other</option>
    </select>
  </div>
  <div class="form-row">'''

raw = open(PATH, "rb").read()
text = raw.decode("utf-8").replace("\r\n", "\n")
cnt = text.count(anchor)
already = 'name="source_known"' in text
print("anchor count:", cnt, "already applied:", already)
if already:
    print("SKIP - already applied")
elif cnt == 1:
    text = text.replace(anchor, addition, 1)
    out = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    open(PATH, "wb").write(out)
    print("APPLIED; CRLF:", out.count(b"\r\n"), "LF:", out.count(b"\n"))
else:
    print("ABORT - anchor not unique")
