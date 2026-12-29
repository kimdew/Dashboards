# -*- coding: utf-8 -*-
# 2026-12-29 09:00 점검 반영:
#  - 최저가 변동 0건(하락 0 · 신규 최저가 0 · 최저매물 빠짐 0) — 55개 행 최저가 모두 직전(12-28 18:00)과 동일
#    (이매동신3단지 37평 20억 청구공인 302동 5/12층 동향 유지 확인)
#  - 매물 수 671→666건(-5): 까치롯데,선경 27평 23→22 · 신정1단지주공 25평 18→17 · 신정7단지상록 33평 8→7 ·
#    강남데시앙포레 25평 21→20 · 푸른마을 31평 9→8 (증가 없음)
#  - 55개 행 단순평균 21억 1,712→21억 1,685(-27만)
#  - 평균·건수 변동 7행: row-20·26·13·15·104·113·116
#  - 실거래 58개 평형 전수 재확인: 최신 실거래(대표값) 변동 2건
#    ① row-28 신정8단지현대성우 25평: 2026.12.25 3층 11억 7,000 (직전 2026.12.19 4층 12억 7,500)
#       → gap -12.2% → -4.3%
#    ② row-116 푸른마을 31평: 2026.12.12 11층 24억 5,000 (직전 2026.11.23 1층 23억 8,000)
#       → gap -3.8% → -6.5%
#  - KPI '실거래 대비 가장 낮은 곳': 신정8단지현대성우 25평 -12.2% → 올림픽훼밀리타운 31평 -10.8% (row-117)
#  - TOP3 회전수(중개사 N곳) 변동: row-52 TOP1 5→4곳 · row-114 TOP3 26→25곳 · row-117 TOP1·2·3 15→14·19→18·18→17곳
#    (row-23 TOP3 3위 2670246769 7→6곳은 기존 90㎡ 목록 유지 규칙에 따라 건드리지 않음)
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
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.end(), h.index('</details>', m.end())


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:90])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


def pk(v):
    eok, man = divmod(v, 10000)
    return ('%d억' % eok) if man == 0 else ('%d억 %s' % (eok, format(man, ',')))


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-28 18:00 KST', 'Last updated: 2026-12-29 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-28 15:00) 대비 최저가 하락 3건</span>',
     '<span class="chg-badge">직전 점검(12-28 18:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,712</div>', '<div class="v" id="k-avg">21억 1,685</div>')
sub1('<b id="c-total">671</b>', '<b id="c-total">666</b>')
sub1('58<small>개 평형 · 671건</small>', '58<small>개 평형 · 666건</small>')
sub1('<a href="#row-28" class="kpi kpi-link"><div class="k">실거래 대비 가장 낮은 곳 <span class="go">바로가기 ↓</span></div>'
     '<div class="v" id="k-gap" style="font-size:15px">신정8단지현대성우 25평 <small style="color:#2563eb">-12.2%</small></div></a>',
     '<a href="#row-117" class="kpi kpi-link"><div class="k">실거래 대비 가장 낮은 곳 <span class="go">바로가기 ↓</span></div>'
     '<div class="v" id="k-gap" style="font-size:15px">올림픽훼밀리타운 31평 <small style="color:#2563eb">-10.8%</small></div></a>')

# ---------- 평균·건수 변동 7행 ----------
AC = [
    ('row-20', '18억 1,429', '18억 1,286', None, None, None),
    ('row-26', '18억 652', '18억 364', 23, 22, '1,124'),
    ('row-13', '13억 1,278', '13억 1,353', 18, 17, '1,044'),
    ('row-15', '15억 4,688', '15억 3,929', 8, 7, '670'),
    ('row-104', '22억 5,857', '22억 6,150', 21, 20, '787'),
    ('row-113', '27억 7,455', '27억 8,545', None, None, None),
    ('row-116', '24억 6,000', '24억 4,250', 9, 8, '930'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '<span class="v">%d건 / %s세대</span>' % (no, sed), '<span class="v">%d건 / %s세대</span>' % (nn, sed))

# ---------- 실거래 갱신 2행 ----------
TX = {
    'row-28': [('2026-12-25', 117000, 3), ('2026-12-19', 127500, 4), ('2026-12-11', 124000, 9)],
    'row-116': [('2026-12-12', 245000, 11), ('2026-12-04', 250000, 5), ('2026-11-23', 238000, 1)],
}


def build_deals3(deals):
    out = '<td class="deals3">'
    for d, pr, fl in deals:
        out += '<div class="dline"><b>%s</b> <span class="dmeta">%s·%d층</span></div>' % (pk(pr), d[2:].replace('-', '.'), fl)
    out += '</td>'
    return out


for rid, deals in TX.items():
    b = rowblock(rid)
    old3 = re.search(r'<td class="deals3">.*?</td>', b, re.S).group(0)
    set_row(rid, old3, build_deals3(deals))
    i, j = detail_span(rid)
    seg = h[i:j]
    m = re.search(r'<div class="rrow"><span class="k">최근 실거래</span>.*?(?=<div class="rrow"><span class="k">(?!최근 3건</span>|&nbsp;</span>))', seg, re.S)
    assert m, rid
    d0, pr0, fl0 = deals[0]
    block = '<div class="rrow"><span class="k">최근 실거래</span><span class="v">%s (%s, %d층)</span></div>' % (pk(pr0), d0.replace('-', '.'), fl0)
    for n, (d, pr, fl) in enumerate(deals):
        k = '최근 3건' if n == 0 else '&nbsp;'
        block += '<div class="rrow"><span class="k">%s</span><span class="v">%s · %s · %d층</span></div>' % (k, d.replace('-', '.'), pk(pr), fl)
    seg = seg[:m.start()] + block + seg[m.end():]
    h = h[:i] + seg + h[j:]

# ---------- gap 갱신 (row-28 · row-116) ----------
set_row('row-28', '<td class="gap down">-12.2%</td>', '<td class="gap down">-4.3%</td>')
set_row('row-116', '<td class="gap down">-3.8%</td>', '<td class="gap down">-6.5%</td>')
detail_sub1('row-116', '<span class="k">최저 호가 − 실거래</span><span class="v">-3.8%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-16,000 (-6.5%)</span>')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 3행 ----------
# row-52 TOP1 2668476451 중개사 5곳→4곳
i, j = detail_span('row-52')
seg = h[i:j]
k = seg.index('2668476451')
e = seg.index('</a>', k)
sub = seg[k:e]
assert sub.count('<span>중개사5곳</span>') == 1
seg = seg[:k] + sub.replace('<span>중개사5곳</span>', '<span>중개사4곳</span>', 1) + seg[e:]
h = h[:i] + seg + h[j:]

# row-114 TOP3 2669256429 중개사 26곳→25곳
i, j = detail_span('row-114')
seg = h[i:j]
k = seg.index('2669256429')
e = seg.index('</a>', k)
sub = seg[k:e]
assert sub.count('<span>중개사26곳</span>') == 1
seg = seg[:k] + sub.replace('<span>중개사26곳</span>', '<span>중개사25곳</span>', 1) + seg[e:]
h = h[:i] + seg + h[j:]

# row-117 TOP1·2·3 중개사 수 15→14 · 19→18 · 18→17
for art, old, new in [('2670720779', '<span>중개사15곳</span>', '<span>중개사14곳</span>'),
                      ('2670725734', '<span>중개사19곳</span>', '<span>중개사18곳</span>'),
                      ('2670710952', '<span>중개사18곳</span>', '<span>중개사17곳</span>')]:
    i, j = detail_span('row-117')
    seg = h[i:j]
    k = seg.index(art)
    e = seg.index('</a>', k)
    sub = seg[k:e]
    assert sub.count(old) == 1, (art, old)
    seg = seg[:k] + sub.replace(old, new, 1) + seg[e:]
    h = h[:i] + seg + h[j:]

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
