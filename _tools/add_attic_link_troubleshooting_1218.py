#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
补 troubleshooting 页（排期表「周五补 troubleshooting 页」）：
1. Preventing 段补 attic 相关 li + 内链到新页
2. Still stuck 链接列表补新页链接（让新页获得入链，消除孤岛）
保持纯 CRLF，幂等。
"""
import sys

P = 'exhaust-fan-troubleshooting-guide.html'
CRLF = '\r\n'

# 1) Preventing 段：在「Size the fan to the room」li 后加 attic li（内链到新页）
OLD_UL = ('<li>Size the fan to the room from the start — an undersized fan run at full speed '
          'is noisier and wears faster.</li>')
NEW_UL = OLD_UL + (
    '<li>Never vent the discharge straight into an attic or other unvented enclosed space — '
    'the moisture has nowhere to go and condenses on rafters. See '
    '<a href="/exhaust-fan-attic-venting-installation-errors" style="color:#C0392B;font-weight:700;">'
    '5 installation errors that waste the fan</a>.</li>'
)

# 2) Still stuck 链接列表：在 Resources Library 前加新页链接
OLD_LINK = ('<li><a href="/resources" style="color:#C0392B;font-weight:700;">'
            'Resources Library</a></li>')
NEW_LINK = (
    '<li><a href="/exhaust-fan-attic-venting-installation-errors" '
    'style="color:#C0392B;font-weight:700;">Exhaust Fan Venting Into the Attic: '
    '5 Mistakes That Waste the Fan</a></li>\n'
    '<li><a href="/resources" style="color:#C0392B;font-weight:700;">'
    'Resources Library</a></li>'
)

def main():
    dry = '--apply' not in sys.argv
    data = open(P, encoding='utf-8').read()
    # 归一化为 LF 以便比较（文本模式读入已是 \n）
    results = []
    for label, old, new in [('① Preventing段 attic li', OLD_UL, NEW_UL),
                            ('② Still stuck 新页链接', OLD_LINK, NEW_LINK)]:
        cnt = data.count(old)
        results.append((label, cnt))
        if cnt != 1:
            print(f'[FAIL] {label}: 锚点出现 {cnt} 次 (应为1) -> 跳过')
            continue
        if new in data:
            print(f'[IDEMPOTENT] {label}: 已存在 -> 跳过')
            continue
        data = data.replace(old, new, 1)
        print(f'[OK] {label}: 已替换')
    if dry:
        print('--- DRY-RUN（未写盘）---')
        for label, cnt in results:
            print(f'  {label}: {cnt}次')
        return
    # 归一化为纯 CRLF
    out = data.replace('\r\n', '\n').replace('\n', CRLF)
    open(P, 'wb').write(out.encode('utf-8'))
    b = open(P, 'rb').read()
    print(f'[APPLY] 已写入。CRLF={b.count(CRLF.encode())} LF={b.count(b"\n")-b.count(CRLF.encode())}')
    print(f'[CHECK] 新页链接出现: {b.count(b"attic-venting-installation-errors")}')

if __name__ == '__main__':
    main()
