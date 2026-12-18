# -*- coding: utf-8 -*-
"""
落地 ①.1 + ①.2 (2026-12-18)
①.1 认证页：HS Codes 段后补 ZATCA 官方免费税则查询 + SABER 交叉核对外链
①.2 电压页：沙特 127V 合规红线段（耐用表述，不写死到期年份）
标准六步：dry-run -> apply -> 幂等复跑 -> 门禁
"""
import sys, io

BASE = r"D:\WorkBuddy\2026-10-08-15-46-08\site"
CERT = BASE + r"\saber-saso-exhaust-fan-certification.html"
VOLT = BASE + r"\exhaust-fan-60hz-gulf-voltage.html"

CRLF = b"\r\n"

# ---------- ①.1 认证页 ----------
OLD_CERT = b"standard rejection trigger.</p>"
NEW_CERT = (
    b"standard rejection trigger.</p>"
    + CRLF + CRLF
    + b"""  <div class="note">
    <p><strong>Check the current rule yourself &mdash; free and official.</strong> Saudi Arabia runs an official tariff lookup where you enter the HS code or a product description and get three answers in one screen: whether the item is allowed, which procedures apply (for fans, SABER conformity), and the customs duty rate. Classification is the importer&rsquo;s responsibility, so checking it before you ship is what separates a compliant supplier from one who discovers the problem at the port.</p>
    <p style="margin:10px 0 0;"><a href="https://zatca.gov.sa/en/eServices/Pages/eServices-220.aspx" target="_blank" rel="noopener" style="color:#C0392B;font-weight:700;">ZATCA Integrated Customs Tariff Inquiry</a> &mdash; search by HS code, description, chapter or section; free, no login, about 5 minutes. Cross-check the same code on the <a href="https://saber.sa/" target="_blank" rel="noopener" style="color:#C0392B;font-weight:700;">SABER platform</a> to see which technical regulation and certificate type it triggers.</p>
  </div>"""
    + CRLF
)

# ---------- ①.2 电压页 ----------
OLD_VOLT = b"confirm it rather than assuming.</p>"
NEW_VOLT = (
    b"confirm it rather than assuming.</p>"
    + CRLF + CRLF
    + b"""  <div class="note">
    <p><strong>For Saudi Arabia, specify 220/230 V &mdash; never a 127 V unit.</strong> Saudi Arabia does not accept appliances rated for a single 127 V supply; the market takes 220 V or 230 V, or a dual-voltage unit rated 100&ndash;230 V. A 127 V-only fan is the classic &ldquo;cleared at port, then blocked&rdquo; mistake. Our Saudi-bound fans are built with a 220 V 60 Hz motor, and we confirm the exact nameplate voltage before production.</p>
  </div>"""
    + CRLF
)


def run(dry):
    results = []
    for label, path, old, new in [
        ("①.1 认证页官方税则工具", CERT, OLD_CERT, NEW_CERT),
        ("①.2 电压页127V红线", VOLT, OLD_VOLT, NEW_VOLT),
    ]:
        data = open(path, "rb").read()
        cnt = data.count(old)
        results.append((label, path, cnt))
        if cnt != 1:
            print(f"[FAIL] {label}: 锚点出现 {cnt} 次 (应为 1) -> 跳过")
            continue
        # 幂等断言：把 new 归一化为纯 CRLF 后再比较（与磁盘一致）
        new_crlf = new.replace(b"\r\n", b"\n").replace(b"\n", CRLF)
        if new_crlf in data:
            print(f"[IDEMPOTENT] {label}: 已存在，跳过")
            continue
        newdata = data.replace(old, new, 1)
        # 归一化为纯 CRLF（确保新内容行尾一致）
        newdata = newdata.replace(b"\r\n", b"\n").replace(b"\n", CRLF)
        delta = len(newdata) - len(data)
        if dry:
            print(f"[DRY] {label}: 将插入 {delta:+d} 字节 -> OK")
        else:
            open(path, "wb").write(newdata)
            print(f"[APPLY] {label}: 已写入 {delta:+d} 字节")
            # 幂等复跑断言
            again = open(path, "rb").read()
            print(f"   [幂等] 锚点 now={again.count(old)} (应为1), new in file={new in again} (应为True)")
    return results


if __name__ == "__main__":
    dry = "--apply" not in sys.argv
    run(dry)
