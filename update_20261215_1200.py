import re
p='index.html'
h=open(p,encoding='utf-8').read()

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt, (n,old[:80])
    h=h.replace(old,new)

# ---- header / KPI
sub1('<span class="last-upd" id="last-updated">Last updated: 2026-12-15 09:00 KST</span>',
     '<span class="last-upd" id="last-updated">Last updated: 2026-12-15 12:00 KST</span>')
sub1('<span class="chip">실매물 <b id="c-total">685</b>건</span>','<span class="chip">실매물 <b id="c-total">692</b>건</span>')
sub1('<div class="v" id="k-avg">21억 2,857</div>','<div class="v" id="k-avg">21억 2,806</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 685건</small></div>','<div class="v" id="k-rows">58<small>개 평형 · 692건</small></div>')

# ---- chg badge + items
sub1('<span class="chg-badge">직전 점검(12-14 18:00) 대비 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-15 09:00) 대비 최저가 하락 2건</span>')
sub1('      <ul class="chg-list">\n',
     '      <ul class="chg-list">\n'
     '<li class="chg-item"><a class="nm" href="#row-103">수서한아름 36평</a><span class="chg-tag down">최저가 하락</span><span class="chg-val">26억 9,000 → <b>26억 7,000</b> · 107동 저/12층 남향 120㎡ (현대제일, 확인 26.12.10)</span><span class="chg-diff down">-2,000만</span><span class="chg-time">12-15 12:00 점검</span></li>\n'
     '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a><span class="chg-tag down">최저가 하락</span><span class="chg-val">24억 5,000 → <b>24억 4,000</b> · 105동 고/13층 동향 103㎡ (단지내 모두, 확인 26.12.15)</span><span class="chg-diff down">-1,000만</span><span class="chg-time">12-15 12:00 점검</span></li>\n')

# ---- row cells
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

set_cell('row-7','avg','15억 2,455'); set_cell('row-7','cnt','11')
set_cell('row-10','avg','15억 1,308'); set_cell('row-10','cnt','13')
set_cell('row-13','avg','13억 1,001'); set_cell('row-13','cnt','15')
set_cell('row-15','avg','15억 3,900')
set_cell('row-17','avg','18억 1,920'); set_cell('row-17','cnt','25')
set_cell('row-103','min','26억 7,000'); set_cell('row-103','avg','28억 1,316'); set_cell('row-103','gap',('up','+11.3%')); set_cell('row-103','cnt','19')
set_cell('row-112','avg','30억 3,769'); set_cell('row-112','cnt','13')
set_cell('row-116','min','24억 4,000'); set_cell('row-116','avg','25억 6,273'); set_cell('row-116','gap',('up','+2.5%')); set_cell('row-116','cnt','11')

# ---- row-103 detail
i=h.find('(수서한아름 36평)')
assert i>0
seg=h[i:i+3000]
new_seg=seg.replace('<div class="t1"><span class="p">26억 9,000</span> <span class="loc">107동 · 저/12층 · 남향</span></div>',
                    '<div class="t1"><span class="p">26억 7,000</span> <span class="loc">107동 · 저/12층 · 남향</span></div>',1)
new_seg=new_seg.replace('<a class="deal deal-link" href="https://new.land.naver.com/complexes/696?articleNo=2666985737" target="_blank" rel="noopener">',
                        '<a class="deal deal-link" href="https://new.land.naver.com/complexes/696?articleNo=2668090438" target="_blank" rel="noopener">',1)
new_seg=new_seg.replace('<div class="t1"><span class="p">27억</span> <span class="loc">103동 · 3/11층 · 남동향</span></div>',
                        '<div class="t1"><span class="p">26억 8,000</span> <span class="loc">104동 · 중/11층 · 남향</span></div>',1)
new_seg=new_seg.replace('<div class="meta"><span>대모·한미 · 확인 26.12.09</span></div>',
                        '<div class="meta"><span>황금 · 확인 26.12.15</span></div>',1)
new_seg=new_seg.replace('<span class="k">최저 호가 − 실거래</span><span class="v">+12.1%</span>',
                        '<span class="k">최저 호가 − 실거래</span><span class="v">+11.3%</span>',1)
new_seg=new_seg.replace('<span class="k">매물 수 / 단지 세대수</span><span class="v">17건 / 498세대</span>',
                        '<span class="k">매물 수 / 단지 세대수</span><span class="v">19건 / 498세대</span>',1)
assert new_seg!=seg
h=h[:i]+new_seg+h[i+3000:]

# ---- row-116 detail
i=h.find('(푸른마을 31평)')
assert i>0
seg=h[i:i+3200]
ns=seg.replace('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666941656" target="_blank" rel="noopener">',
               '<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668091011" target="_blank" rel="noopener">',1)
ns=ns.replace('<div class="t1"><span class="p">24억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>',
              '<div class="t1"><span class="p">24억 4,000</span> <span class="loc">105동 · 고/13층 · 동향</span></div>',1)
ns=ns.replace('<div class="feat">1층 · 올수리</div>','<div class="feat">급매 · 단지내 중개</div>',1)
ns=ns.replace('<div class="meta"><span>엘리트 · 확인 26.12.09</span></div>',
              '<div class="meta"><span>모두(단지내) · 확인 26.12.15</span></div>',1)
# old TOP1 becomes TOP2
ns=ns.replace('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666529635" target="_blank" rel="noopener">',
              '<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666941656" target="_blank" rel="noopener">',1)
ns=ns.replace('<div class="t1"><span class="p">25억 5,000</span> <span class="loc">110동 · 중/13층 · 동향</span></div>',
              '<div class="t1"><span class="p">24억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>',1)
ns=ns.replace('<div class="feat">집주인 직매물 · 깨끗한 수리</div>','<div class="feat">1층 · 올수리</div>',1)
ns=ns.replace('<div class="meta"><span>샘터 · 확인 26.12.07</span></div>',
              '<div class="meta"><span>엘리트 · 확인 26.12.09</span></div>',1)
assert ns!=seg
h=h[:i]+ns+h[i+3200:]

# ---- row-116 detail extra: gap + count (search after the segment)
j=h.find('(푸른마을 31평)')
seg2=h[j:j+3200]
seg3=seg2.replace('<span class="k">최저 호가 − 실거래</span><span class="v">+2.9%</span>',
                  '<span class="k">최저 호가 − 실거래</span><span class="v">+2.5%</span>',1)
seg3=seg3.replace('<span class="k">매물 수 / 단지 세대수</span><span class="v">10건 / 930세대</span>',
                  '<span class="k">매물 수 / 단지 세대수</span><span class="v">11건 / 930세대</span>',1)
h=h[:j]+seg3+h[j+3200:]

open(p,'w',encoding='utf-8').write(h)
print('ok', len(h))
