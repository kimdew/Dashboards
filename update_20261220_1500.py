p = 'index.html'
h = open(p, encoding='utf-8').read()


def sub1(old, new, cnt=1):
    global h
    n = h.count(old)
    assert n == cnt, (n, old[:120])
    h = h.replace(old, new)


# 변동 없음: 시각·배지·KPI(건수·평균)·강남데시앙포레 35평 행/상세만 갱신
sub1('Last updated: 2026-12-20 12:00 KST', 'Last updated: 2026-12-20 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-20 09:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-20 12:00) 대비 변동 없음</span>')
sub1('<b id="c-total">692</b>건', '<b id="c-total">693</b>건')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 692건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 693건</small></div>')
sub1('<div class="v" id="k-avg">21억 2,360</div>', '<div class="v" id="k-avg">21억 2,449</div>')
# 강남데시앙포레 35평 (row-106): 매물 6→7건, 평균 24억 6,000→25억 857
sub1('<td class="price avg">24억 6,000</td>', '<td class="price avg">25억 857</td>')
sub1('<td class="hh n">6건</td>\n      </tr>\n<tr class="static-det" data-rg="gangnam-suseo">\n      <td colspan="8">\n        <details class="det-acc">\n          <summary>최저 매물 · 실거래 상세 보기 (강남데시앙포레 35평)</summary>',
     '<td class="hh n">7건</td>\n      </tr>\n<tr class="static-det" data-rg="gangnam-suseo">\n      <td colspan="8">\n        <details class="det-acc">\n          <summary>최저 매물 · 실거래 상세 보기 (강남데시앙포레 35평)</summary>')
sub1('<div class="rrow"><span class="k">매물 수 / 단지 세대수</span><span class="v">6건 / 787세대</span></div>',
     '<div class="rrow"><span class="k">매물 수 / 단지 세대수</span><span class="v">7건 / 787세대</span></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
