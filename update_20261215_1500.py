import re
p='index.html'
h=open(p,encoding='utf-8').read()

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt, (n,old[:80])
    h=h.replace(old,new)

# ---- header / KPI
sub1('Last updated: 2026-12-15 12:00 KST','Last updated: 2026-12-15 15:00 KST')
sub1('<b id="c-total">692</b>','<b id="c-total">687</b>')
sub1('<div class="v" id="k-avg">21억 2,806</div>','<div class="v" id="k-avg">21억 2,768</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 692건</small></div>','<div class="v" id="k-rows">58<small>개 평형 · 687건</small></div>')

# ---- chg badge + item
sub1('<span class="chg-badge">직전 점검(12-15 09:00) 대비 최저가 하락 2건</span>',
     '<span class="chg-badge">직전 점검(12-15 12:00) 대비 최저가 하락 1건</span>')
sub1('      <ul class="chg-list">\n',
     '      <ul class="chg-list">\n'
     '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a><span class="chg-tag down">최저가 하락</span><span class="chg-val">24억 4,000 → <b>23억 5,000</b> · 110동 1/13층 동향 103㎡ (양지, 확인 26.12.15)</span><span class="chg-diff down">-9,000만</span><span class="chg-time">12-15 15:00 점검</span></li>\n')

# ---- row cell helpers
def rowblock(rid):
    m=re.search(r'<tr class="row" [^>]*id="'+rid+r'">.*?</tr>',h,re.S)
    assert m, rid
    return m

def set_cell(rid,cls,new):
    global h
    b=rowblock(rid).group(0); b2=b
    if cls=='min':
        b2=re.sub(r'<td class="price min">[^<]*', '<td class="price min">'+new+' ', b, count=1)
    elif cls=='avg':
        b2=re.sub(r'<td class="price avg">[^<]*<', '<td class="price avg">'+new+'<', b, count=1)
    elif cls=='cnt':
        b2=re.sub(r'<td class="hh [^"]*">\d+건<', '<td class="hh n">'+new+'건<', b, count=1)
    elif cls=='gap':
        b2=re.sub(r'<td class="gap[^"]*">[^<]*<', '<td class="gap '+new[0]+'">'+new[1]+'<', b, count=1)
    elif cls=='flr':
        b2=re.sub(r'<span class="flr[^"]*">[^<]*<', '<span class="flr">'+new+'<', b, count=1)
    assert b2!=b, (rid,cls)
    h=h.replace(b,b2,1)

# 이매한신 25평: 25→24건, 평균 18억2,042
set_cell('row-17','avg','18억 2,042'); set_cell('row-17','cnt','24')
# 장미8단지현대 30평: 15→13건, 평균 16억1,038
set_cell('row-24','avg','16억 1,038'); set_cell('row-24','cnt','13')
# 아름5단지풍림 37평: 평균 23억6,667
set_cell('row-42','avg','23억 6,667')
# 이매성지 31평: 평균 20억5,440
set_cell('row-49','avg','20억 5,440')
# 푸른마을 31평: 최저 23억5,000, 평균 25억5,364, 실거래 대비 -1.3%
set_cell('row-116','min','23억 5,000'); set_cell('row-116','flr','1/13층')
set_cell('row-116','avg','25억 5,364'); set_cell('row-116','gap',('down','-1.3%'))
# 올림픽훼밀리타운 31평: 34건, 평균 24억7,529
set_cell('row-117','avg','24억 7,529'); set_cell('row-117','cnt','34')

# ---- row-116 detail
i=h.find('(푸른마을 31평)')
assert i>0
seg=h[i:i+3200]
ns=seg
ns=ns.replace('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668091011" target="_blank" rel="noopener">',
              '<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668252269" target="_blank" rel="noopener">',1)
ns=ns.replace('<div class="t1"><span class="p">24억 4,000</span> <span class="loc">105동 · 고/13층 · 동향</span></div>',
              '<div class="t1"><span class="p">23억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>',1)
ns=ns.replace('<div class="feat">급매 · 단지내 중개</div>','<div class="feat">1층 · 올수리 · 중개사 6곳</div>',1)
ns=ns.replace('<div class="meta"><span>모두(단지내) · 확인 26.12.15</span></div>',
              '<div class="meta"><span>양지 · 확인 26.12.15</span></div>',1)
# old TOP1 → TOP2
ns=ns.replace('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666941656" target="_blank" rel="noopener">',
              '<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668091011" target="_blank" rel="noopener">',1)
ns=ns.replace('<div class="t1"><span class="p">24억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>',
              '<div class="t1"><span class="p">24억 4,000</span> <span class="loc">105동 · 고/13층 · 동향</span></div>',1)
ns=ns.replace('<div class="feat">1층 · 올수리</div>','<div class="feat">급매 · 단지내 중개</div>',1)
ns=ns.replace('<div class="meta"><span>엘리트 · 확인 26.12.09</span></div>',
              '<div class="meta"><span>모두(단지내) · 확인 26.12.15</span></div>',1)
# old TOP2 → TOP3
ns=ns.replace('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2664050580" target="_blank" rel="noopener">',
              '<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666941656" target="_blank" rel="noopener">',1)
ns=ns.replace('<div class="t1"><span class="p">25억 5,000</span> <span class="loc">110동 · 중/13층 · 남향</span></div>',
              '<div class="t1"><span class="p">24억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>',1)
ns=ns.replace('<div class="meta"><span>가이드 · 확인 26.12.04</span></div>',
              '<div class="meta"><span>엘리트 · 확인 26.12.09</span></div>',1)
ns=ns.replace('<span class="k">최저 호가 − 실거래</span><span class="v">+2.5%</span>',
              '<span class="k">최저 호가 − 실거래</span><span class="v">-1.3%</span>',1)
assert ns!=seg
h=h[:i]+ns+h[i+3200:]

open(p,'w',encoding='utf-8').write(h)
print('ok', len(h))
