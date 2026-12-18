import re
p = 'index.html'
h = open(p, encoding='utf-8').read()

def sub1(old, new, cnt=1):
    global h
    n = h.count(old)
    assert n == cnt, (n, old[:140])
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

def detail_seg(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j

def detail_sub1(rid, old, new):
    global h
    i, j = detail_seg(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:120])
    h = h[:i] + seg.replace(old, new) + h[j:]

# 1) Last updated + badge
sub1('Last updated: 2026-12-17 18:00 KST', 'Last updated: 2026-12-18 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-17 15:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-17 18:00) 대비 변동 없음</span>')

# 2) 이매한신 25평 (row-17): 최저가 매물 실체 정정 + 신규 실거래 17억 8,000(26.12.07·8층)
b = rowblock('row-17').group(0)
b2 = b.replace('<td class="price min">17억 8,000 <span class="flr warn-flr">12/12층</span></td>',
               '<td class="price min">17억 8,000 <span class="flr">3/25층</span></td>', 1)
assert b2 != b
b = b2
old_deals = ('<div class="dline"><b>17억 1,500</b> <span class="dmeta">26.10.28·1층</span></div>'
             '<div class="dline"><b>17억 4,000</b> <span class="dmeta">26.10.27·2층</span></div>'
             '<div class="dline"><b>11억 8,600</b> <span class="out">이상거래</span> <span class="dmeta">26.10.26·8층</span></div>')
new_deals = ('<div class="dline"><b>17억 8,000</b> <span class="dmeta">26.12.07·8층</span></div>'
             '<div class="dline"><b>17억 1,500</b> <span class="dmeta">26.10.28·1층</span></div>'
             '<div class="dline"><b>17억 4,000</b> <span class="dmeta">26.10.27·2층</span></div>')
assert b.count(old_deals) == 1
b = b.replace(old_deals, new_deals, 1)
assert b.count('<td class="gap up">+4.4%</td>') == 1
b = b.replace('<td class="gap up">+4.4%</td>', '<td class="gap">0.0%</td>', 1)
assert b.count('<td class="hh n">22건</td>') == 1
b = b.replace('<td class="hh n">22건</td>', '<td class="hh n">20건</td>', 1)
h = h.replace(rowblock('row-17').group(0), b, 1)
set_avg('row-17', '18억 1,600')

detail_sub1('row-17',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">17억 1,500 (2026.10.28, 1층)</span></div>',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">17억 8,000 (2026.12.07, 8층)</span></div>')
detail_sub1('row-17',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.10.28 · 17억 1,500 · 1층 / 2026.10.27 · 17억 4,000 · 2층 / 2026.10.26 · 11억 8,600 · 8층(이상거래)</span></div>',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.07 · 17억 8,000 · 8층 / 2026.10.28 · 17억 1,500 · 1층 / 2026.10.27 · 17억 4,000 · 2층</span></div>')
detail_sub1('row-17', '22건 / 1,184세대', '20건 / 1,184세대')
# TOP1 매물을 실제 최저 매물(211동 3/25층 남동향 17억 8,000)로 정정
detail_sub1('row-17',
            'href="https://new.land.naver.com/complexes/2578?articleNo=2666024497"',
            'href="https://new.land.naver.com/complexes/2578?articleNo=2667849418"')
detail_sub1('row-17',
            '<div class="t1"><span class="p">17억 9,000</span> <span class="loc">207동 · 12/12층 · 남동향</span></div>\n                <div class="feat">탑층 · 입주물건 · 전망</div>\n                <div class="meta"><span>한신공인중개사 사무소</span><span>확인매물</span><span>확인 2026.12.04</span></div>',
            '<div class="t1"><span class="p">17억 8,000</span> <span class="loc">211동 · 3/25층 · 남동향</span></div>\n                <div class="feat">추천매물 · 로열동 · 확장올수리 · 광역교통</div>\n                <div class="meta"><span>금탑공인중개사사무소</span><span>확인매물</span><span>확인 2026.12.14</span></div>')

# 3) 장미1단지동부 32평 (row-8): 신규 실거래 17억 2,000(26.12.01·15층)
b = rowblock('row-8').group(0)
old8 = ('<div class="dline"><b>16억 5,000</b> <span class="dmeta">26.10.01·16층</span></div>'
        '<div class="dline"><b>15억 7,000</b> <span class="dmeta">26.07.03·12층</span></div>'
        '<div class="dline"><b>16억</b> <span class="dmeta">26.06.18·8층</span></div>')
new8 = ('<div class="dline"><b>17억 2,000</b> <span class="dmeta">26.12.01·15층</span></div>'
        '<div class="dline"><b>16억 5,000</b> <span class="dmeta">26.10.01·16층</span></div>'
        '<div class="dline"><b>15억 7,000</b> <span class="dmeta">26.07.03·12층</span></div>')
b2 = b.replace(old8, new8, 1)
assert b2 != b, 'row-8 deals'
b = b2
assert b.count('<td class="gap down">-1.2%</td>') == 1
b = b.replace('<td class="gap down">-1.2%</td>', '<td class="gap down">-5.2%</td>', 1)
h = h.replace(rowblock('row-8').group(0), b, 1)

detail_sub1('row-8',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">16억 5,000 (2026.10.01, 16층)</span></div>',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">17억 2,000 (2026.12.01, 15층)</span></div>')
detail_sub1('row-8', '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.10.01 · 16억 5,000 · 16층</span></div>',
            '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.01 · 17억 2,000 · 15층 / 2026.10.01 · 16억 5,000 · 16층 / 2026.07.03 · 15억 7,000 · 12층</span></div>')
detail_sub1('row-8', '<span class="k">최저 호가 − 실거래</span><span class="v">-2,000 (-1.2%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-9,000 (-5.2%)</span>')

# 4) 매물 수·평균 변동 행
set_avg('row-28', '12억 2,185'); set_cnt('row-28', '27건')
detail_sub1('row-28', '28건 / 1,239세대', '27건 / 1,239세대')
set_avg('row-39', '18억 3,286'); set_cnt('row-39', '7건')
detail_sub1('row-39', '9건 / 706세대', '7건 / 706세대')
set_avg('row-104', '22억 5,111'); set_cnt('row-104', '18건')
detail_sub1('row-104', '19건 / 787세대', '18건 / 787세대')
set_avg('row-108', '27억 7,783'); set_cnt('row-108', '23건')
detail_sub1('row-108', '29건 / 570세대', '23건 / 570세대')

# 5) KPI
sub1('<b id="c-total">695</b>', '<b id="c-total">688</b>')
sub1('<div class="v" id="k-avg">21억 2,674</div>', '<div class="v" id="k-avg">21억 2,671</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 695건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 688건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
