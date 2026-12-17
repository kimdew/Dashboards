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

def detail_seg(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j

# 1) Last updated + badge
sub1('Last updated: 2026-12-17 15:00 KST', 'Last updated: 2026-12-17 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-17 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-17 15:00) 대비 최저가 하락 1건</span>')

# 2) chg-list: 새 변동 1건 맨 앞에 추가
newitem = ('<li class="chg-item"><a class="nm" href="#row-101">삼익 26평</a>'
           '<span class="chg-tag down">최저가 하락</span>'
           '<span class="chg-val">22억 → <b>21억 9,000</b> · 405동 저/15층 남향 86㎡ (미래원, 확인 26.12.11, 내부 부분수리·컨디션 깔끔, 즉시입주, 1,000만 인하)</span>'
           '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-17 18:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n', '<ul class="chg-list">\n' + newitem)

# 3) 삼익 26평 행
sub1('<td class="price min">22억 <span class="flr">저/15층</span></td>',
     '<td class="price min">21억 9,000 <span class="flr">저/15층</span></td>')
set_avg('row-101', '23억 9,036')
i, j = detail_seg('row-101')
seg = h[i:j]
assert seg.count('<td class="gap down">-4.3%</td>') == 1
seg = seg.replace('<td class="gap down">-4.3%</td>', '<td class="gap down">-4.8%</td>')
assert seg.count('<span class="k">최저 호가 − 실거래</span><span class="v">-4.3%</span>') == 1
seg = seg.replace('<span class="k">최저 호가 − 실거래</span><span class="v">-4.3%</span>',
                  '<span class="k">최저 호가 − 실거래</span><span class="v">-4.8%</span>')
old1 = '<div class="t1"><span class="p">22억</span> <span class="loc">405동 · 저/15층 · 남향</span></div>\n                <div class="feat">재건축 추진중 · 준주거 종상향 거론</div>'
new1 = '<div class="t1"><span class="p">21억 9,000</span> <span class="loc">405동 · 저/15층 · 남향</span></div>\n                <div class="feat">내부 부분수리 · 컨디션 깔끔 · 투자추천 (1,000만 인하)</div>'
assert seg.count(old1) == 1, seg.count(old1)
seg = seg.replace(old1, new1)
h = h[:i] + seg + h[j:]

# 4) 매물 수·평균 변동 행
set_avg('row-20', '18억 1,304'); set_cnt('row-20', '23건')
set_avg('row-28', '12억 1,929'); set_cnt('row-28', '28건')
set_avg('row-15', '15억 3,900'); set_cnt('row-15', '10건')
set_avg('row-53', '25억 4,500'); set_cnt('row-53', '10건')
set_avg('row-104', '22억 5,895'); set_cnt('row-104', '19건')

# 5) 상세 매물 수
def detail_sub1(rid, old, new):
    global h
    i, j = detail_seg(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old)
    h = h[:i] + seg.replace(old, new) + h[j:]

detail_sub1('row-20', '24건 / 1,132세대', '23건 / 1,132세대')
detail_sub1('row-28', '27건 / 1,239세대', '28건 / 1,239세대')
detail_sub1('row-15', '8건 / 670세대', '10건 / 670세대')
detail_sub1('row-53', '11건 / 388세대', '10건 / 388세대')
detail_sub1('row-104', '18건 / 787세대', '19건 / 787세대')

# 6) KPI
sub1('<b id="c-total">691</b>', '<b id="c-total">695</b>')
sub1('<div class="v" id="k-avg">21억 2,650</div>', '<div class="v" id="k-avg">21억 2,674</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 691건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 695건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
