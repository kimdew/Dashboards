# -*- coding: utf-8 -*-
# 2026-12-26 09:00 점검 반영
# - 최저가 변동 0건 (58개 평형 최저가·대표매물 모두 12-25 18:00과 동일) -> #chg-box 배지만 갱신
# - 매물 수 687 -> 674 (-13), 55개 행 단순평균 21억 2,070 -> 21억 2,016
# - 평균·건수 변동 9행, TOP3 변동 2행(row-11 3위 교체, row-31 매물 1건 소멸로 2개)
# - 실거래(시세 탭·front-api) 58개 평형 전수 재확인: 최신 실거래(대표값) 변동 0건,
#   최근 3건 목록만 7행 갱신(row-38·42·47·107·110·112·117)
p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    import re
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:100])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_span(rid):
    import re
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    i = m.end()
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:90])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-25 18:00 KST', 'Last updated: 2026-12-26 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-25 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-25 18:00) 대비 변동 없음</span>')
sub1('<b id="c-total">687</b>', '<b id="c-total">674</b>')
sub1('<div class="v" id="k-avg">21억 2,070</div>', '<div class="v" id="k-avg">21억 2,016</div>')
sub1('58<small>개 평형 · 687건</small>', '58<small>개 평형 · 674건</small>')

# ---------- 평균·건수 변동 9행 ----------
AC = [
    ('row-17', '17억 9,947', '17억 9,833', 19, 18, '1,184'),
    ('row-11', '16억 8,857', '16억 9,000', 7, 6, '1,082'),
    ('row-24', '16억 1,594', '16억 1,367', 16, 15, '2,136'),
    ('row-15', '15억 4,389', '15억 4,688', 9, 8, '670'),
    ('row-31', '22억 8,333', '22억 7,500', 3, 2, '588'),
    ('row-107', '25억 1,357', '25억 1,583', 14, 12, '570'),
    ('row-109', '26억 1,200', '26억 259', 30, 27, '740'),
    ('row-113', '27억 4,769', '27억 4,750', 13, 12, '628'),
    ('row-116', '25억 818', '24억 9,333', 11, 9, '930'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
    detail_sub1(rid, '<span class="v">%d건 / %s세대</span>' % (no, sed),
                '<span class="v">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3: row-11 (장미1단지코오롱 32평) 3위 교체 ----------
i, j = detail_span('row-11')
seg = h[i:j]
k = seg.index('최저가 매물 TOP 3</h4>')
a_start = seg.index('<a class="deal deal-link"', k)
a_end = seg.index('\n              </div>\n              <div class="box">', a_start)
anchors = []
pos = a_start
while True:
    nxt = seg.find('<a class="deal deal-link"', pos)
    if nxt == -1 or nxt >= a_end:
        break
    close = seg.index('</a>', nxt) + len('</a>')
    anchors.append(seg[nxt:close])
    pos = close
assert len(anchors) == 3, len(anchors)
a1, a2, a3 = anchors
assert '2670226978' in a1 and '2664019917' in a2 and '2669430925' in a3
# 직전 2위(2664019917)가 목록에서 사라져, 3위였던 2669430925가 2위로 올라오고 새 매물 2670227067이 3위 진입
a2n = a3.replace('<div class="rank g">3</div>', '<div class="rank g">2</div>')
assert a2n != a3
a3new = '''<a class="deal deal-link" href="https://new.land.naver.com/complexes/2217?articleNo=2670227067" target="_blank" rel="noopener">
              <div class="rank g">3</div>
              <div class="body">
                <div class="t1"><span class="p">16억 9,000</span> <span class="loc">117동 · 3/16층 · 남향</span></div>
                <div class="feat">정상입주 · 샷시포함올수리</div>
                <div class="meta"><span>미래공인중개사사무소</span><span>중개사2곳</span><span>확인 2026.12.24</span></div>
              </div>
            </a>'''
new_block = a1 + '\n                ' + a2n + '\n                ' + a3new
seg2 = seg[:a_start] + new_block + seg[a_end:]
h = h[:i] + seg2 + h[j:]

# ---------- TOP3: row-31 (이매금강 36평) 매물 3->2건, 3위 제거 ----------
i, j = detail_span('row-31')
seg = h[i:j]
k = seg.index('최저가 매물 TOP 3</h4>')
a_start = seg.index('<a class="deal deal-link"', k)
a_end = seg.index('\n              </div>\n              <div class="box">', a_start)
anchors = []
pos = a_start
while True:
    nxt = seg.find('<a class="deal deal-link"', pos)
    if nxt == -1 or nxt >= a_end:
        break
    close = seg.index('</a>', nxt) + len('</a>')
    anchors.append(seg[nxt:close])
    pos = close
assert len(anchors) == 3, len(anchors)
assert '2664269659' in anchors[0] and '2665192720' in anchors[1] and '2664112194' in anchors[2]
new_block = anchors[0] + '\n                ' + anchors[1]
seg2 = seg[:a_start] + new_block + seg[a_end:]
h = h[:i] + seg2 + h[j:]

# ---------- 실거래 최근 3건 갱신 7행 ----------
# row-38 이매진흥 37평: 3건째 동일날짜(2025.06.26) 18억 12층(API 첫 항목)
set_row('row-38', '<div class="dline"><b>16억 5,000</b> <span class="dmeta">25.06.26·20층</span></div>',
        '<div class="dline"><b>18억</b> <span class="dmeta">25.06.26·12층</span></div>')
detail_sub1('row-38', '<span class="v">2025.06.26 · 16억 5,000 · 20층</span>',
            '<span class="v">2025.06.26 · 18억 · 12층</span>')

# row-42 아름5단지풍림 37평: 3건째 2025.08.15 16억 5,000 2층(이전 확인에서 누락)
set_row('row-42', '<div class="dline"><b>17억 6,000</b> <span class="dmeta">25.07.05·15층</span></div>',
        '<div class="dline"><b>16억 5,000</b> <span class="dmeta">25.08.15·2층</span></div>')
detail_sub1('row-42', '<span class="v">2025.07.05 · 17억 6,000 · 15층</span>',
            '<span class="v">2025.08.15 · 16억 5,000 · 2층</span>')

# row-47 이매동신9단지 31평: 3건째 2025.09.07 16억 6층(이전 확인에서 누락)
set_row('row-47', '<div class="dline"><b>14억 8,500</b> <span class="dmeta">25.05.12·4층</span></div>',
        '<div class="dline"><b>16억</b> <span class="dmeta">25.09.07·6층</span></div>')
detail_sub1('row-47', '<span class="v">2025.05.12 · 14억 8,500 · 4층</span>',
            '<span class="v">2025.09.07 · 16억 · 6층</span>')

# row-107 한솔마을 25평: 3건째 2026.05.26 20억 6,100 1층 직거래(이상거래)
set_row('row-107', '<div class="dline"><b>24억 6,000</b> <span class="dmeta">26.05.14·1층</span></div>',
        '<div class="dline"><b>20억 6,100</b> <span class="out">이상거래</span> <span class="dmeta">26.05.26·1층</span></div>')
detail_sub1('row-107', '<span class="v">2026.07.06 26억 2층 · 2026.06.08 26억 5,000 2층 · 2026.05.14 24억 6,000 1층</span>',
            '<span class="v">2026.07.06 26억 2층 · 2026.06.08 26억 5,000 2층 · 2026.05.26 20억 6,100 <span class="out">이상거래</span> 1층</span>')

# row-110 상록수 30평: 1건 -> 3건
set_row('row-110', '<td class="deals3"><div class="dline"><b>28억</b> <span class="dmeta">26.10.17·5층</span></div></td>',
        '<td class="deals3"><div class="dline"><b>28억</b> <span class="dmeta">26.10.17·5층</span></div><div class="dline"><b>32억 5,000</b> <span class="dmeta">26.01.30·2층</span></div><div class="dline"><b>26억 4,000</b> <span class="out">이상거래</span> <span class="dmeta">25.05.07·4층</span></div></td>')
detail_sub1('row-110', '<span class="v">2026.10.17 28억 5층</span>',
            '<span class="v">2026.10.17 28억 5층 · 2026.01.30 32억 5,000 2층 · 2025.05.07 26억 4,000 <span class="out">이상거래</span> 4층</span>')

# row-112 가람 30평: 1건 -> 3건
set_row('row-112', '<td class="deals3"><div class="dline"><b>30억 5,000</b> <span class="dmeta">26.09.19·2층</span></div></td>',
        '<td class="deals3"><div class="dline"><b>30억 5,000</b> <span class="dmeta">26.09.19·2층</span></div><div class="dline"><b>30억 7,500</b> <span class="dmeta">26.05.22·2층</span></div><div class="dline"><b>34억 3,000</b> <span class="dmeta">25.12.18·2층</span></div></td>')
detail_sub1('row-112', '<span class="v">2026.09.19 30억 5,000 2층</span>',
            '<span class="v">2026.09.19 30억 5,000 2층 · 2026.05.22 30억 7,500 2층 · 2025.12.18 34억 3,000 2층</span>')

# row-117 올림픽훼밀리타운 31평(103B): 11.11 4층 25억이 유효 거래로 확인돼 2·3위 갱신
set_row('row-117', '<td class="deals3"><div class="dline"><b>25억</b> <span class="dmeta">26.11.14·7층</span></div><div class="dline"><b>25억</b> <span class="dmeta">26.11.02·8층</span></div><div class="dline"><b>25억 5,000</b> <span class="dmeta">26.10.28·15층</span></div></td>',
        '<td class="deals3"><div class="dline"><b>25억</b> <span class="dmeta">26.11.14·7층</span></div><div class="dline"><b>25억</b> <span class="dmeta">26.11.11·4층</span></div><div class="dline"><b>25억</b> <span class="dmeta">26.11.02·8층</span></div></td>')
detail_sub1('row-117', '<span class="v">2026.11.14 25억 7층 · 2026.11.02 25억 8층 · 2026.10.28 25억 5,000 15층</span>',
            '<span class="v">2026.11.14 25억 7층 · 2026.11.11 25억 4층 · 2026.11.02 25억 8층</span>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
