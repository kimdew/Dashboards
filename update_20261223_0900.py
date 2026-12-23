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
# 매물 최저가·건수·평균 변동 없음: 시각·배지만 갱신, chg-list 추가 없음
sub1('Last updated: 2026-12-22 18:00 KST', 'Last updated: 2026-12-23 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-22 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-22 18:00) 대비 변동 없음</span>')

# KPI '실거래 대비 가장 낮은 곳': 강남데시앙포레 25평 -9.0% → 신정8단지현대성우 25평 -12.2%
sub1('<a href="#row-104" class="kpi kpi-link">', '<a href="#row-28" class="kpi kpi-link">')
sub1('강남데시앙포레 25평 <small style="color:#2563eb">-9.0%</small>',
     '신정8단지현대성우 25평 <small style="color:#2563eb">-12.2%</small>')

# ---------- row-3 이매삼성 32평: 새 실거래 19억 9,000 (2026.12.21, 11층, 106㎡) ----------
# 최저 19억 5,000 vs 19억 9,000 → -4,000 (-2.0%)
set_row('row-3',
        '<td class="deals3"><div class="dline"><b>17억 7,000</b> <span class="dmeta">26.08.17·1층</span></div><div class="dline"><b>18억 4,900</b> <span class="dmeta">26.05.16·11층</span></div><div class="dline"><b>17억</b> <span class="dmeta">26.03.14·5층</span></div></td>',
        '<td class="deals3"><div class="dline"><b>19억 9,000</b> <span class="dmeta">26.12.21·11층</span></div><div class="dline"><b>17억 7,000</b> <span class="dmeta">26.08.17·1층</span></div><div class="dline"><b>18억 4,900</b> <span class="dmeta">26.05.16·11층</span></div></td>')
set_row('row-3', '<td class="gap up">+10.2%</td>', '<td class="gap down">-2.0%</td>')
detail_sub1('row-3',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">17억 7,000 (2026.08.17, 1층)</span></div>',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">19억 9,000 (2026.12.21, 11층)</span></div>')
detail_sub1('row-3',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.08.17 · 17억 7,000 · 1층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.05.16 · 18억 4,900 · 11층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.03.14 · 17억 · 5층</span></div>',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.21 · 19억 9,000 · 11층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.08.17 · 17억 7,000 · 1층</span></div><div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.05.16 · 18억 4,900 · 11층</span></div>')
detail_sub1('row-3',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">1억 8,000 (+10.2%)</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-4,000 (-2.0%)</span></div>')

# ---------- row-28 신정8단지현대성우 25평: 새 실거래 12억 7,500 (2026.12.19, 4층, 82㎡) ----------
# 최저 11억 2,000 vs 12억 7,500 → -12.2%
set_row('row-28',
        '<td class="deals3"><div class="dline"><b>12억 500</b> <span class="dmeta">26.12.04·15층</span></div><div class="dline"><b>12억 3,000</b> <span class="dmeta">26.11.17·13층</span></div><div class="dline"><b>12억 5,000</b> <span class="dmeta">26.10.30·8층</span></div></td>',
        '<td class="deals3"><div class="dline"><b>12억 7,500</b> <span class="dmeta">26.12.19·4층</span></div><div class="dline"><b>12억 500</b> <span class="dmeta">26.12.04·15층</span></div><div class="dline"><b>12억 3,000</b> <span class="dmeta">26.11.17·13층</span></div></td>')
set_row('row-28', '<td class="gap down">-7.1%</td>', '<td class="gap down">-12.2%</td>')
detail_sub1('row-28',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">12억 500 (2026.12.04, 15층)</span></div>',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">12억 7,500 (2026.12.19, 4층)</span></div>')
detail_sub1('row-28',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.04 · 12억 500 · 15층 / 2026.11.21 · 12억 · 11층 / 2026.11.17 · 12억 3,000 · 13층</span></div>',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.19 · 12억 7,500 · 4층 / 2026.12.04 · 12억 500 · 15층 / 2026.11.21 · 12억 · 11층</span></div>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
