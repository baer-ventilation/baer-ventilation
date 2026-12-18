#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
依据「产品页写了一堆，谷歌就是不来抓？先把内链理顺再说」一文的三条规则：
1) 每个在意的页至少一条站内入链 —— attic 页目前仅 1 条
2) 锚文字描述清楚 —— 用 "5 installation errors that waste the fan"，不用"点击这里"
3) 在正文相关语境处链 —— 放 exhaust-fans 枢纽页 Common Mistakes 列表，讲"排风排入阁楼"

字节级替换，保持纯 CRLF，幂等。
"""
import sys

P = 'exhaust-fans.html'
CRLF = b'\r\n'

OLD = (b'<li><strong>No intake path.</strong> An exhaust fan cannot move air out if '
       b'replacement air cannot get in. Provide a gap or intake grille.</li>')
NEW = OLD + CRLF + (
    b'<li><strong>Venting straight into an unvented attic or roof cavity.</strong> '
    b'The moisture has nowhere to go and condenses on the rafters. See the '
    b'<a href="/exhaust-fan-attic-venting-installation-errors" '
    b'style="color:#C0392B;font-weight:700;">5 installation errors that waste the fan</a> '
    b'for this and four other field complaints.</li>'
)

def main():
    dry = '--apply' not in sys.argv
    data = open(P, 'rb').read()
    cnt = data.count(OLD)
    print(f'锚点出现次数: {cnt} (应为1)')
    if cnt != 1:
        print('[FAIL] 跳过')
        return
    if b'attic-venting-installation-errors' in data:
        print('[IDEMPOTENT] 已存在，跳过')
        return
    newdata = data.replace(OLD, NEW, 1)
    if dry:
        print(f'[DRY-RUN] 将插入 {len(newdata)-len(data):+d} 字节，未写盘')
        return
    open(P, 'wb').write(newdata)
    b = open(P, 'rb').read()
    print(f'[APPLY] 已写入。CRLF={b.count(CRLF)} LF={b.count(bytes([10]))-b.count(CRLF)}')
    print(f'[CHECK] attic链接出现: {b.count(b"attic-venting-installation-errors")}')

if __name__ == '__main__':
    main()
