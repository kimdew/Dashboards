import re,io
p='index.html'
h=open(p,encoding='utf-8').read()
orig=h

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt, (n,old[:70])
    h=h.replace(old,new)

# ---- header / KPI
sub1('<span class="last-upd" id="last-updated">Last updated: 2026-12-14 18:00 KST</span>',
     '<span class="last-upd" id="last-updated">Last updated: 2026-12-15 09:00 KST</span>')
sub1('<span class="chip">실매물 <b id="c-total">684</b>건</span>','<span class="chip">실매물 <b id="c-total">685</b>건</span>')
sub1('<div class="v" id="k-avg">21억 2,929</div>','<div class="v" id="k-avg">21억 2,857</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 684건</small></div>','<div class="v" id="k-rows">58<small>개 평형 · 685건</small></div>')

# ---- chg badge + item
sub1('<span class="chg-badge">직전 점검(12-14 15:00) 대비 최저가 하락 2건 · 18:00 부분 점검(35개 단지 중 14개 확인, 나머지 21개 단지는 15:00 값 유지)</span>',
     '<span class="chg-badge">직전 점검(12-14 18:00) 대비 최저매물 빠짐 1건</span>')
sub1('      <ul class="chg-list">\n',
     '      <ul class="chg-list">\n<li class="chg-item"><a class="nm" href="#row-104">강남데시앙포레 25평</a><span class="chg-tag up">최저매물 빠짐</span><span class="chg-val">20억 9,000 → <b>21억</b> · 101동 저/13층 남향 81A (같은 호실 중개사 3곳, 20.9억 매물 소멸)</span><span class="chg-diff up">+1,000만</span><span class="chg-time">12-15 09:00 점검</span></li>\n')

# ---- rows
def rowblock(rid):
    m=re.search(r'<tr class="row" [^>]*id="'+rid+r'">.*?</tr>',h,re.S)
    assert m, rid
    return m

def set_cell(rid,cls,new):
    global h
    m=rowblock(rid); b=m.group(0)
    if cls=='min':
        b2=re.sub(r'<td class="price min">[^<]*', '<td class="price min">'+new+' ', b, count=1)
    elif cls=='avg':
        b2=re.sub(r'<td class="price avg">[^<]*<', '<td class="price avg">'+new+'<', b, count=1)
    elif cls=='cnt':
        b2=re.sub(r'<td class="hh [^"]*">\d+건<', '<td class="hh n">'+new+'건<', b, count=1)
    elif cls=='gap':
        b2=re.sub(r'<td class="gap[^"]*">[^<]*<', '<td class="gap '+new[0]+'">'+new[1]+'<', b, count=1)
    h=h.replace(b,b2,1)

set_cell('row-2','avg','18억 2,500')
set_cell('row-7','avg','15억 2,500'); set_cell('row-7','cnt','10')
set_cell('row-15','avg','15억 4,050')
set_cell('row-24','avg','16억 1,567')
set_cell('row-28','avg','12억 1,926'); set_cell('row-28','gap',('down','-7.1%'))
set_cell('row-41','avg','20억 889'); set_cell('row-41','cnt','18')
set_cell('row-53','avg','25억 4,231'); set_cell('row-53','cnt','13')
set_cell('row-112','avg','30억 4,333'); set_cell('row-112','cnt','12')
set_cell('row-115','avg','23억 3,074')
set_cell('row-104','min','21억'); set_cell('row-104','avg','22억 5,944'); set_cell('row-104','gap',('down','-8.2%'))
set_cell('row-13','gap',('up','+5.9%'))
set_cell('row-54','gap',('down','-3.8%'))

# ---- deals rows
sub1('<div class="dline"><b>13억 3,000</b> <span class="dmeta">26.12.09·11층</span></div>',
     '<div class="dline"><b>11억 8,000</b> <span class="dmeta">26.12.12·1층</span></div>')
sub1('<div class="dline"><b>12억</b> <span class="dmeta">26.11.21·11층</span></div>',
     '<div class="dline"><b>12억 500</b> <span class="dmeta">26.12.04·15층</span></div>')
sub1('<div class="dline"><b>21억</b> <span class="dmeta">26.11.18·2층</span></div>',
     '<div class="dline"><b>21억 1,000</b> <span class="dmeta">26.11.21·15층</span></div>')

# ---- details
# row-104 TOP1 price + 실거래 패널
sub1('<div class="t1"><span class="p">20억 9,000</span> <span class="loc">101동 · 저/13층 · 남향</span></div>',
     '<div class="t1"><span class="p">21억</span> <span class="loc">101동 · 저/13층 · 남향</span></div>')
sub1('<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-8.6%</span></div>',
     '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-8.2%</span></div>')
sub1('<div class="rrow"><span class="k">매물 수 / 단지 세대수</span><span class="v">19건 / 787세대</span></div>',
     '<div class="rrow"><span class="k">매물 수 / 단지 세대수</span><span class="v">18건 / 787세대</span></div>')
# row-13 detail
sub1('<div class="rrow"><span class="k">최근 실거래</span><span class="v">13억 3,000 (2026.12.09, 11층)</span></div>',
     '<div class="rrow"><span class="k">최근 실거래</span><span class="v">11억 8,000 (2026.12.12, 1층)</span></div>')
sub1('<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.09 · 13억 3,000 · 11층</span></div>',
     '<div class="rrow"><span class="k">최근 3건</span><span class="v">2026.12.12 · 11억 8,000 · 1층</span></div>')
sub1('<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-8,000 (-6.0%)</span></div>',
     '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">+7,000 (+5.9%)</span></div>')
# row-28 detail
sub1('<div class="rrow"><span class="k">최근 실거래</span><span class="v">12억 (2026.11.21, 11층)</span></div>',
     '<div class="rrow"><span class="k">최근 실거래</span><span class="v">12억 500 (2026.12.04, 15층)</span></div>')
sub1('<span class="v">2026.11.21 · 12억 · 11층 / 2026.11.17 · 12억 3,000 · 13층 / 2026.10.30 · 12억 5,000 · 8층</span>',
     '<span class="v">2026.12.04 · 12억 500 · 15층 / 2026.11.21 · 12억 · 11층 / 2026.11.17 · 12억 3,000 · 13층</span>')

open(p,'w',encoding='utf-8').write(h)
print('written, delta chars', len(h)-len(orig))
