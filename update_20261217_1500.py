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

def detail_sub1(rid, old, new):
    global h
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new) + h[j:]

# 1) Last updated + badge (변동 없음 — 58개 평형 최저가 전부 직전과 동일)
sub1('Last updated: 2026-12-17 12:00 KST', 'Last updated: 2026-12-17 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-17 09:00) 대비 최저가 하락 2건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-17 12:00) 대비 변동 없음</span>')

# 2) 행 값 (최저가 변동 없음 · 매물 수/평균만 변동)
set_avg('row-3', '20억 4,500'); set_cnt('row-3', '10건')
set_avg('row-15', '15억 3,063'); set_cnt('row-15', '8건')
set_avg('row-23', '14억 9,000'); set_cnt('row-23', '24건')
set_avg('row-28', '12억 1,593')
set_avg('row-53', '25억 4,091')
set_avg('row-109', '26억 1,963'); set_cnt('row-109', '27건')
set_avg('row-113', '27억 4,769'); set_cnt('row-113', '13건')

# 3) 상세 매물 수
detail_sub1('row-15', '10건 / 670세대', '8건 / 670세대')
detail_sub1('row-23', '23건 / 2,136세대', '24건 / 2,136세대')
detail_sub1('row-28', '24건 / 1,239세대', '27건 / 1,239세대')
detail_sub1('row-109', '26건 / 740세대', '27건 / 740세대')
detail_sub1('row-113', '12건 / 628세대', '13건 / 628세대')

# 4) KPI
sub1('<b id="c-total">689</b>', '<b id="c-total">691</b>')
sub1('<div class="v" id="k-avg">21억 2,649</div>', '<div class="v" id="k-avg">21억 2,650</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 689건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 691건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
