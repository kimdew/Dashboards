# -*- coding: utf-8 -*-
# 2026-12-30 09:00 점검 반영:
#  - 최저가 변동 0건(하락 0 · 신규 최저가 0 · 최저매물 빠짐 0) — 58개 평형 최저가 모두 직전(12-29 18:00)과 동일
#    (이매동신3단지 37평 20억 유지 확인 · 상록수 30평 27억 5,000 유지 확인 · row-23 장미8단지현대 27평 합산 최저 14억 3,000 유지)
#  - 매물 수 684건 유지 · 55개 행 단순평균 21억 1,646 유지 · 헤더 35/35 일치(35개 모두 직전과 동일)
#  - TOP3 목록 갱신 0개 행. TOP3 앵커 중개사 수(회전수) 변동 2행: row-114 3위 2670720630 10→9곳 · row-117 3위 2670812699 17→16곳
#  - 최근 실거래 58개 평형 전수 재확인: 최신 실거래(대표값) 변동 0건.
#    3748 신정8단지현대성우 25평(25평) 최근 3건 목록에 신규 등록 거래 1건 추가:
#      2026.12.23 10층 11억 500 중개거래 (직전 3건: 12.25 11억 7,000 · 12.19 12억 7,500 · 12.11 12억 4,000 → 12.11 9층 12억 4,000 밀림)
#      → row-28 실거래 3건 목록만 교체, 최신 대표값(12.25 11억 7,000 3층)과 gap -4.3%는 그대로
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


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-29 18:00 KST', 'Last updated: 2026-12-30 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-29 15:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-29 18:00) 대비 변동 없음</span>')

# ---------- row-28 신정8단지현대성우 25평: 최근 실거래 3건 목록 교체 ----------
set_row('row-28',
        '<div class="dline"><b>12억 7,500</b> <span class="dmeta">26.12.19·4층</span></div>'
        '<div class="dline"><b>12억 4,000</b> <span class="dmeta">26.12.11·9층</span></div>',
        '<div class="dline"><b>11억 500</b> <span class="dmeta">26.12.23·10층</span></div>'
        '<div class="dline"><b>12억 7,500</b> <span class="dmeta">26.12.19·4층</span></div>')
detail_sub1('row-28',
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.12.19 · 12억 7,500 · 4층</span></div>'
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.12.11 · 12억 4,000 · 9층</span></div>',
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.12.23 · 11억 500 · 10층</span></div>'
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.12.19 · 12억 7,500 · 4층</span></div>')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 2행 ----------
for rid, art, old, new in [
    ('row-114', '2670720630', '<span>중개사10곳</span>', '<span>중개사9곳</span>'),
    ('row-117', '2670812699', '<span>중개사17곳</span>', '<span>중개사16곳</span>'),
]:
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
