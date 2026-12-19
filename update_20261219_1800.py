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
sub1('Last updated: 2026-12-19 15:00 KST', 'Last updated: 2026-12-19 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-19 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-19 15:00) 대비 변동 없음</span>')

# 2) row cells: avg / count (최저가 변동 없음, 매물 수·평균만 갱신)
set_avg('row-28', '12억 2,375'); set_cnt('row-28', '28건')
set_avg('row-13', '13억 1,059'); set_cnt('row-13', '17건')
set_avg('row-37', '20억 2,588'); set_cnt('row-37', '17건')
set_avg('row-116', '25억 3,250'); set_cnt('row-116', '12건')

# 3) detail counts
detail_sub1('row-28', '27건 / 1,239세대', '28건 / 1,239세대')
detail_sub1('row-13', '18건 / 1,044세대', '17건 / 1,044세대')
detail_sub1('row-37', '16건 / 828세대', '17건 / 828세대')
detail_sub1('row-116', '11건 / 930세대', '12건 / 930세대')

# 4) KPI
sub1('<b id="c-total">695</b>', '<b id="c-total">697</b>')
sub1('<div class="v" id="k-avg">21억 2,347</div>', '<div class="v" id="k-avg">21억 2,390</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 695건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 697건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
