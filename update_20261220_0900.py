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
sub1('Last updated: 2026-12-19 18:00 KST', 'Last updated: 2026-12-20 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-19 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-19 18:00) 대비 변동 없음</span>')

# 2) row cells: avg / count (최저가 변동 없음, 매물 수·평균만 갱신)
set_avg('row-23', '14억 8,870'); set_cnt('row-23', '23건')
set_avg('row-30', '20억 1,200'); set_cnt('row-30', '10건')
set_avg('row-41', '20억 375'); set_cnt('row-41', '16건')
set_avg('row-103', '27억 9,706'); set_cnt('row-103', '17건')
set_avg('row-107', '25억 313'); set_cnt('row-107', '16건')

# 3) detail counts
detail_sub1('row-23', '24건 / 2,136세대', '23건 / 2,136세대')
detail_sub1('row-30', '9건 / 588세대', '10건 / 588세대')
detail_sub1('row-41', '17건 / 876세대', '16건 / 876세대')
detail_sub1('row-103', '18건 / 498세대', '17건 / 498세대')
detail_sub1('row-107', '17건 / 570세대', '16건 / 570세대')

# 4) KPI
sub1('<b id="c-total">697</b>', '<b id="c-total">692</b>')
sub1('<div class="v" id="k-avg">21억 2,390</div>', '<div class="v" id="k-avg">21억 2,360</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 697건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 692건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
