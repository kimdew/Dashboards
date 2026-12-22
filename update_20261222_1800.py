import re

p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:100])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_span(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


# ---------- global header / KPI ----------
# 변동 없음(최저가 하락/신규/빠짐 0건): 시각·배지만 갱신, chg-list 추가 없음
sub1('Last updated: 2026-12-22 15:00 KST', 'Last updated: 2026-12-22 18:00 KST')
sub1('<b id="c-total">682</b>', '<b id="c-total">684</b>')
sub1('id="k-avg">21억 2,264<', 'id="k-avg">21억 2,246<')
sub1('개 평형 · 682건', '개 평형 · 684건')
sub1('<span class="chg-badge">직전 점검(12-22 12:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-22 15:00) 대비 변동 없음</span>')

# ---------- avg / count rows ----------
# row-54 아름6단지선경 31평: 15→16건, 평균 22억 2,467→22억 2,000
set_row('row-54', '<td class="price avg">22억 2,467</td>', '<td class="price avg">22억 2,000</td>')
set_row('row-54', '<td class="hh n">15건</td>', '<td class="hh n">16건</td>')
detail_sub1('row-54', '<span class="v">15건 / 262세대</span>', '<span class="v">16건 / 262세대</span>')

# row-108 한솔마을 33평: 평균 27억 6,143→27억 5,667 (건수 21 그대로)
set_row('row-108', '<td class="price avg">27억 6,143</td>', '<td class="price avg">27억 5,667</td>')

# row-109 상록수 27평: 27→28건, 평균 26억 1,963→26억 1,929
set_row('row-109', '<td class="price avg">26억 1,963</td>', '<td class="price avg">26억 1,929</td>')
set_row('row-109', '<td class="hh n">27건</td>', '<td class="hh n">28건</td>')
detail_sub1('row-109', '<span class="v">27건 / 740세대</span>', '<span class="v">28건 / 740세대</span>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
