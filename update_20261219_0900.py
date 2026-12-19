import re
p = 'index.html'
h = open(p, encoding='utf-8').read()


def sub1(old, new, cnt=1):
    global h
    n = h.count(old)
    assert n == cnt, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m


def set_avg(rid, new):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="price avg">[^<]*<', '<td class="price avg">' + new + '<', b, count=1)
    assert b2 != b, rid
    h = h.replace(b, b2, 1)


def set_cnt(rid, new):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="hh[^"]*">[^<]*<', '<td class="hh n">' + new + '<', b, count=1)
    assert b2 != b, rid
    h = h.replace(b, b2, 1)


def set_gap(rid, new, cls):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="gap[^"]*">[^<]*</td>', '<td class="gap ' + cls + '">' + new + '</td>', b, count=1)
    assert b2 != b, rid
    h = h.replace(b, b2, 1)


def detail_span(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new) + h[j:]


# 1) Last updated + badge (변동 없음)
sub1('Last updated: 2026-12-18 18:00 KST', 'Last updated: 2026-12-19 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-18 15:00) 대비 최저가 하락 3건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-18 18:00) 대비 변동 없음</span>')

# 2) row cells: avg / count (최저가 변동 없음, 매물 수·평균만 갱신)
set_avg('row-10', '15억 250'); set_cnt('row-10', '16건')
set_avg('row-11', '16억 8,000'); set_cnt('row-11', '9건')
set_avg('row-33', '20억 9,333'); set_cnt('row-33', '9건')
set_avg('row-37', '20억 1,313'); set_cnt('row-37', '16건')
set_avg('row-38', '22억 2,000')
set_avg('row-49', '20억 4,750'); set_cnt('row-49', '24건')
set_avg('row-53', '25억 3,889'); set_cnt('row-53', '9건')
set_avg('row-101', '23억 8,630'); set_cnt('row-101', '27건')
set_avg('row-106', '24억 6,000'); set_cnt('row-106', '6건')
set_avg('row-109', '26억 2,231'); set_cnt('row-109', '26건')
set_avg('row-112', '30억 846')
set_avg('row-116', '25억 4,000'); set_cnt('row-116', '11건')

# 3) detail counts
detail_sub1('row-10', '17건 / 1,082세대', '16건 / 1,082세대')
detail_sub1('row-11', '10건 / 1,082세대', '9건 / 1,082세대')
detail_sub1('row-33', '11건 / 710세대', '9건 / 710세대')
detail_sub1('row-37', '17건 / 828세대', '16건 / 828세대')
detail_sub1('row-49', '25건 / 168세대', '24건 / 168세대')
detail_sub1('row-53', '10건 / 388세대', '9건 / 388세대')
detail_sub1('row-101', '28건 / 645세대', '27건 / 645세대')
detail_sub1('row-106', '7건 / 787세대', '6건 / 787세대')
detail_sub1('row-109', '27건 / 740세대', '26건 / 740세대')
detail_sub1('row-116', '12건 / 930세대', '11건 / 930세대')

# 4) 실거래 갱신 — 아름1단지건영 37평: 18억 2,500 (2026.12.11, 9층) 신규
sub1('<td class="deals3"><div class="dline"><b>18억 3,000</b> <span class="dmeta">26.06.04·11층</span></div><div class="dline"><b>16억 5,000</b> <span class="dmeta">26.05.13·2층</span></div><div class="dline"><b>18억 5,000</b> <span class="dmeta">26.04.01·8층</span></div></td>',
     '<td class="deals3"><div class="dline"><b>18억 2,500</b> <span class="dmeta">26.12.11·9층</span></div><div class="dline"><b>18억 3,000</b> <span class="dmeta">26.06.04·11층</span></div><div class="dline"><b>16억 5,000</b> <span class="dmeta">26.05.13·2층</span></div></td>')
set_gap('row-39', '-1.9%', 'down')
detail_sub1('row-39', '<div class="rrow"><span class="k">최근 실거래</span><span class="v">18억 3,000 (2026.06.04, 11층)</span></div>',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">18억 2,500 (2026.12.11, 9층)</span></div>')
detail_sub1('row-39', '<span class="v">2026.06.04 · 18억 3,000 · 11층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.05.13 · 16억 5,000 · 2층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.04.01 · 18억 5,000 · 8층</span></div>',
            '<span class="v">2026.12.11 · 18억 2,500 · 9층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.06.04 · 18억 3,000 · 11층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.05.13 · 16억 5,000 · 2층</span></div>')

# 5) 실거래 갱신 — 탑경남 27평: 15억 4,000 (2026.12.09, 13층) 신규 (같은 가격, gap 유지)
sub1('<td class="deals3"><div class="dline"><b>15억 4,000</b> <span class="dmeta">26.10.21·9층</span></div><div class="dline"><b>14억 6,000</b> <span class="dmeta">26.07.08·15층</span></div><div class="dline"><b>14억</b> <span class="out">계약취소</span> <span class="dmeta">26.02.04·10층</span></div></td>',
     '<td class="deals3"><div class="dline"><b>15억 4,000</b> <span class="dmeta">26.12.09·13층</span></div><div class="dline"><b>15억 4,000</b> <span class="dmeta">26.10.21·9층</span></div><div class="dline"><b>14억 6,000</b> <span class="dmeta">26.07.08·15층</span></div></td>')

# 6) KPI
sub1('<b id="c-total">697</b>', '<b id="c-total">686</b>')
sub1('<div class="v" id="k-avg">21억 2,552</div>', '<div class="v" id="k-avg">21억 2,398</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 697건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 686건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
