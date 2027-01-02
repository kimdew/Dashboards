# -*- coding: utf-8 -*-
# 2027-01-02 09:00 점검 반영:
#  - 최저가 변동 0건(하락·신규·빠짐 상승 모두 없음): 58개 평형 최저가 직전과 동일
#  - 매물 수 683→677건(-6): 아름4단지두산삼호 30평 21→20 · 장미8단지현대 27평 25→23 · 삼익 26평 28→27
#    · 수서한아름 36평 20→19 · 강남데시앙포레 25평 20→19
#  - 55개 행 단순평균 21억 1,355→21억 1,307(-48만)
#  - TOP3 목록 갱신 0행(row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 미변경)
#  - TOP3 앵커 중개사 수(회전수) 변동 7건: row-18 #1 2→1곳 · row-44 #3 13→12곳 · row-47 #2 3→2곳
#    · row-47 #3 7→6곳 · row-48 #1 2→1곳 · row-48 #3 6→5곳 · row-51 #1 3→2곳
#  - 실거래 58개 평형 전수 재확인(하루 1회 09:00): 최신 대표값·최근 3건 변동 0건
import json
import re

p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:140])
    h = h.replace(old, new)


def detail_span(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.end(), h.index('</details>', m.end())


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:120])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:100])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2027-01-01 18:00 KST', 'Last updated: 2027-01-02 09:00 KST')
sub1('<span class="chg-badge">직전 점검(15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(18:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,355</div>', '<div class="v" id="k-avg">21억 1,307</div>')
sub1('<b id="c-total">683</b>', '<b id="c-total">677</b>')
sub1('58<small>개 평형 · 683건</small>', '58<small>개 평형 · 677건</small>')

# ---------- 평균·건수 변동 5행 ----------
AC = [
    ('row-20', '18억 1,095', '18억 1,150', 21, 20, '1,132'),
    ('row-23', '14억 8,960', '14억 8,870', 25, 23, '2,136'),
    ('row-101', '23억 8,857', '23억 8,630', 28, 27, '645'),
    ('row-103', '27억 9,300', '27억 7,684', 20, 19, '498'),
    ('row-104', '22억 6,050', '22억 5,316', 20, 19, '787'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
    detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                '">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 앵커 중개사 수(회전수) 변동 7건 ----------
RC = [
    ('row-18', '2667907795', '<span>중개사2곳</span>', ''),
    ('row-44', '2671099497', '<span>중개사13곳</span>', '<span>중개사12곳</span>'),
    ('row-47', '2671155959', '<span>중개사3곳</span>', '<span>중개사2곳</span>'),
    ('row-47', '2670670873', '<span>중개사7곳</span>', '<span>중개사6곳</span>'),
    ('row-48', '2670698677', '<span>중개사2곳</span>', ''),
    ('row-48', '2671124574', '<span>중개사6곳</span>', '<span>중개사5곳</span>'),
    ('row-51', '2668371476', '<span>중개사3곳</span>', '<span>중개사2곳</span>'),
]
for rid, art, old, new in RC:
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index(art)
    e = seg.index('</a>', k)
    sub = seg[k:e]
    assert sub.count(old) == 1, (rid, art, old)
    seg = seg[:k] + sub.replace(old, new, 1) + seg[e:]
    h = h[:i] + seg + h[j:]

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
