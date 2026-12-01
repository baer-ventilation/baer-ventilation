# -*- coding: utf-8 -*-
"""给 4 个含表单页的可见字段补 label for + id（字节级，保持 CRLF）。
用法: python _tools/fix_form_labels_1201.py [--apply]
"""
import os, sys, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

HIDDEN = 'style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;"'

# 首页：label 已存在，只补 for + id
HOME = [
    ('<label class="form-label" data-i18n="inq-name">',
     '<label class="form-label" data-i18n="inq-name" for="inq-name">'),
    ('<input type="text" name="name" class="form-input" placeholder="Your Name" required>',
     '<input type="text" id="inq-name" name="name" class="form-input" placeholder="Your Name" required>'),
    ('<label class="form-label" data-i18n="inq-email">',
     '<label class="form-label" data-i18n="inq-email" for="inq-email">'),
    ('<input type="email" name="email" class="form-input" placeholder="Work Email" required>',
     '<input type="email" id="inq-email" name="email" class="form-input" placeholder="Work Email" required>'),
    ('<label class="form-label" data-i18n="inq-wa">',
     '<label class="form-label" data-i18n="inq-wa" for="inq-whatsapp">'),
    ('<input type="text" name="whatsapp" class="form-input" placeholder="+86...">',
     '<input type="text" id="inq-whatsapp" name="whatsapp" class="form-input" placeholder="+86...">'),
    ('<label class="form-label" data-i18n="inq-type">PRODUCT TYPE</label>',
     '<label class="form-label" data-i18n="inq-type" for="inq-product_type">PRODUCT TYPE</label>'),
    ('<select name="product_type" class="form-input">',
     '<select id="inq-product_type" name="product_type" class="form-input">'),
    ('<label class="form-label" data-i18n="inq-req">',
     '<label class="form-label" data-i18n="inq-req" for="inq-requirements">'),
    ('<textarea name="requirements" class="form-input" rows="4" placeholder="Quantities, certifications, or custom requests..."></textarea>',
     '<textarea id="inq-requirements" name="requirements" class="form-input" rows="4" placeholder="Quantities, certifications, or custom requests..."></textarea>'),
]

# 联系页：无 label，补隐藏 label + id
def contact_pairs(lang):
    labels = {
        "en": ("Name", "Email", "Company", "Country / Market", "Product Interest", "Estimated Quantity", "Detailed Requirements"),
        "zh": ("姓名", "邮箱", "公司名称", "国家 / 市场", "意向产品", "预计数量", "详细需求"),
        "ar": ("الاسم", "البريد", "الشركة", "الدولة / السوق", "المنتج المطلوب", "الكمية المتوقعة", "المتطلبات التفصيلية"),
    }[lang]
    fields = [
        ("name", '<input type="text" name="name" class="form-input"', 'inq-name', labels[0]),
        ("email", '<input type="email" name="email" class="form-input"', 'inq-email', labels[1]),
        ("company", '<input type="text" name="company" class="form-input"', 'inq-company', labels[2]),
        ("country", '<input type="text" name="country" class="form-input"', 'inq-country', labels[3]),
        ("product", '<select name="product" class="form-input">', 'inq-product', labels[4]),
        ("quantity", '<input type="text" name="quantity" class="form-input"', 'inq-quantity', labels[5]),
        ("requirements", '<textarea name="requirements" class="form-input"', 'inq-requirements', labels[6]),
    ]
    out = []
    for name, old, fid, label in fields:
        new = f'<label for="{fid}" {HIDDEN}>{label}</label>' + old.replace('name="', f'id="{fid}" name="', 1)
        out.append((old, new))
    return out

TARGETS = [
    ("index.html", HOME),
    ("contact/index.html", contact_pairs("en")),
    ("zh/contact/index.html", contact_pairs("zh")),
    ("ar/contact/index.html", contact_pairs("ar")),
]

total = 0
for rel, pairs in TARGETS:
    path = os.path.join(ROOT, rel)
    raw = open(path, "rb").read()
    before = (raw.count(b"\r\n"), raw.count(b"\n") - raw.count(b"\r\n"), len(raw))
    data = raw
    changed = 0
    for old, new in pairs:
        ob, nb = old.encode("utf-8"), new.encode("utf-8")
        if ob not in data:
            key = 'id="' if 'id="' in new else ('for="' if 'for="' in new else "")
            marker = new.split(key)[1].split('"')[0].encode() if key else b"__none__"
            if marker in data:
                print(f"  SKIP already applied: {rel} :: {old[:50]}")
                continue
            raise SystemExit(f"MISSING anchor: {rel} :: {old}")
        cnt = data.count(ob)
        if cnt != 1:
            raise SystemExit(f"NON-UNIQUE anchor ({cnt}): {rel} :: {old}")
        print(f"  HIT {rel} :: {old[:64]}")
        data = data.replace(ob, nb, 1)
        changed += 1
    total += changed
    after = (data.count(b"\r\n"), data.count(b"\n") - data.count(b"\r\n"), len(data))
    print(f"[{rel}] changes={changed} before={before} after={after}")
    if before[0] != after[0] or before[1] != after[1]:
        raise SystemExit(f"LINE ENDING DRIFT: {rel}")
    if APPLY:
        open(path, "wb").write(data)
        print("  WRITTEN", hashlib.sha256(data).hexdigest()[:16])

print("TOTAL CHANGES:", total, "MODE:", "APPLY" if APPLY else "DRY-RUN")
