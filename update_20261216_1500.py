import re
p='index.html'
h=open(p,encoding='utf-8').read()

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt,(n,old[:100])
    h=h.replace(old,new)

def rowblock(rid):
    m=re.search(r'<tr class="row"[^>]*id="'+rid+r'">.*?</tr>',h,re.S)
    assert m,rid
    return m

def set_avg(rid,new):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="price avg">[^<]*<','<td class="price avg">'+new+'<',b,count=1)
    assert b2!=b,rid
    h=h.replace(b,b2,1)

def set_cnt(rid,new):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="hh[^"]*">[^<]*<','<td class="hh n">'+new+'<',b,count=1)
    assert b2!=b,rid
    h=h.replace(b,b2,1)

def set_min(rid,price,flr):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="price min">[^<]*<span class="flr[^"]*">[^<]*</span></td>',
              '<td class="price min">'+price+' <span class="flr">'+flr+'</span></td>',b,count=1)
    assert b2!=b,rid
    h=h.replace(b,b2,1)

def set_gap(rid,new,cls):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="gap [^"]*">[^<]*</td>','<td class="gap '+cls+'">'+new+'</td>',b,count=1)
    assert b2!=b,rid
    h=h.replace(b,b2,1)

# 1) Last updated + badge
sub1('Last updated: 2026-12-16 12:00 KST','Last updated: 2026-12-16 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-16 09:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-16 12:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>')

# 2) chg-list: prepend 가람 30평 하락, 푸른마을 31평 최저매물 빠짐
new_items=('<li class="chg-item"><a class="nm" href="#row-112">가람 30평</a>'
 '<span class="chg-tag down">최저가 하락</span>'
 '<span class="chg-val">29억 7,000 → <b>29억 6,000</b> · 108동 중/5층 남향 100.94㎡ (부동산뉴스, 26.12.16 2,000만 하락·최초 29억 8,000, 확인 26.12.11)</span>'
 '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-16 15:00 점검</span></li>\n'
 '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a>'
 '<span class="chg-tag up">최저매물 빠짐</span>'
 '<span class="chg-val">23억 5,000 → <b>24억 4,000</b> · 105동 고/13층 동향 103.49㎡ (단지내 모두, 확인 26.12.15; 110동 1/13층 23.5억 매물 소멸)</span>'
 '<span class="chg-diff up">+9,000만</span><span class="chg-time">12-16 15:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n','<ul class="chg-list">\n'+new_items)

# 3) row cells
set_avg('row-3','20억 3,889')
set_avg('row-7','15억 2,091')
set_avg('row-10','15억 1,571'); set_cnt('row-10','14건')
set_avg('row-23','14억 9,542')
set_avg('row-33','21억 818'); set_cnt('row-33','11건')
set_avg('row-37','20억 1,824'); set_cnt('row-37','17건')
set_avg('row-54','22억 1,688'); set_cnt('row-54','16건')
set_avg('row-101','23억 9,778')
set_min('row-112','29억 6,000','중/5층'); set_avg('row-112','30억 3,286'); set_gap('row-112','-3.0%','down')
set_avg('row-115','23억 2,889')
set_min('row-116','24억 4,000','고/13층'); set_avg('row-116','25억 6,273'); set_gap('row-116','+2.5%','up')
set_avg('row-117','24억 8,765'); set_cnt('row-117','34건')

# 4) 가람 30평 detail: 실거래 대비 + TOP3
old_top=('<a class="deal deal-link" href="https://new.land.naver.com/complexes/860?articleNo=2667537867" target="_blank" rel="noopener">\n'
'              <div class="rank">1</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">29억 7,000</span> <span class="loc">108동 · 중/5층 · 남향</span></div>\n'
'                <div class="feat">트인 조망 · 내부 컨디션 양호</div>\n'
'                <div class="meta"><span>리치 · 확인 26.12.11</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/860?articleNo=2667448992" target="_blank" rel="noopener">\n'
'              <div class="rank g">2</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">29억 8,000</span> <span class="loc">108동 · 중/5층 · 남향</span></div>\n'
'                \n'
'                <div class="meta"><span>부동산뉴스 · 확인 26.12.11</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/860?articleNo=2666766702" target="_blank" rel="noopener">\n'
'              <div class="rank g">3</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">30억 2,000</span> <span class="loc">101동 · 고/5층 · 남향</span></div>\n'
'                \n'
'                <div class="meta"><span>부동산뉴스 · 확인 26.12.08</span></div>\n'
'              </div>\n'
'            </a>')
new_top=('<a class="deal deal-link" href="https://new.land.naver.com/complexes/860?articleNo=2667448992" target="_blank" rel="noopener">\n'
'              <div class="rank">1</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">29억 6,000</span> <span class="loc">108동 · 중/5층 · 남향</span></div>\n'
'                <div class="feat">26.12.16 2,000만 하락(최초 29억 8,000) · 즉시입주 협의 · 방3·욕2 · 관리비 25만원</div>\n'
'                <div class="meta"><span>부동산뉴스 · 확인 26.12.11</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/860?articleNo=2667537867" target="_blank" rel="noopener">\n'
'              <div class="rank g">2</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">29억 7,000</span> <span class="loc">108동 · 중/5층 · 남향</span></div>\n'
'                <div class="feat">트인 조망 · 내부 컨디션 양호</div>\n'
'                <div class="meta"><span>리치 · 확인 26.12.11</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/860" target="_blank" rel="noopener">\n'
'              <div class="rank g">3</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">29억 7,000</span> <span class="loc">108동 · 1/5층 · 남향</span></div>\n'
'                <div class="feat">집주인 매물 · 입주조정 · 조건 조정가능 (목록에서 확인)</div>\n'
'                <div class="meta"><span>샘터 · 확인 26.12.14</span></div>\n'
'              </div>\n'
'            </a>')
sub1(old_top,new_top)

# 5) 푸른마을 31평 detail: TOP3 + 실거래 대비
old_top2=('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668252269" target="_blank" rel="noopener">\n'
'              <div class="rank">1</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">23억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>\n'
'                <div class="feat">1층 · 올수리 · 중개사 6곳</div>\n'
'                <div class="meta"><span>양지 · 확인 26.12.15</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668091011" target="_blank" rel="noopener">\n'
'              <div class="rank g">2</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">24억 4,000</span> <span class="loc">105동 · 고/13층 · 동향</span></div>\n'
'                <div class="feat">급매 · 단지내 중개</div>\n'
'                <div class="meta"><span>모두(단지내) · 확인 26.12.15</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666941656" target="_blank" rel="noopener">\n'
'              <div class="rank g">3</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">24억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>\n'
'                \n'
'                <div class="meta"><span>엘리트 · 확인 26.12.09</span></div>\n'
'              </div>\n'
'            </a>')
new_top2=('<a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2668091011" target="_blank" rel="noopener">\n'
'              <div class="rank">1</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">24억 4,000</span> <span class="loc">105동 · 고/13층 · 동향</span></div>\n'
'                <div class="feat">햇살가득 채광굿 · 컨디션 매우좋음 · 즉시입주 협의</div>\n'
'                <div class="meta"><span>단지내. 모두 · 확인 26.12.15</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/983?articleNo=2666941656" target="_blank" rel="noopener">\n'
'              <div class="rank g">2</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">24억 5,000</span> <span class="loc">110동 · 1/13층 · 동향</span></div>\n'
'                \n'
'                <div class="meta"><span>엘리트 · 확인 26.12.09</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/983" target="_blank" rel="noopener">\n'
'              <div class="rank g">3</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">25억 5,000</span> <span class="loc">110동 · 중/13층 · 동향</span></div>\n'
'                <div class="feat">집주인 직매물 · 깨끗한 수리 상태 (목록에서 확인)</div>\n'
'                <div class="meta"><span>샘터 · 확인 26.12.07</span></div>\n'
'              </div>\n'
'            </a>')
sub1(old_top2,new_top2)

# 6) detail rrow 실거래 대비
sub1('<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-2.6%</span></div>',
     '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-3.0%</span></div>')
sub1('<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-1.3%</span></div>',
     '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">+2.5%</span></div>')

# 7) detail counts (rows with count changes)
sub1('<span class="v">13건 / 1,082세대</span>','<span class="v">14건 / 1,082세대</span>')   # row-10 장미1코오롱 27평
sub1('<span class="v">12건 / 710세대</span>','<span class="v">11건 / 710세대</span>')     # row-33 이매청구 32평
sub1('<span class="v">36건 / 4,494세대</span>','<span class="v">34건 / 4,494세대</span>') # row-117 올림픽 31평

# 8) KPI
sub1('<b id="c-total">693</b>','<b id="c-total">699</b>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 693건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 699건</small></div>')

avgs=[]
for m in re.finditer(r'<td class="price avg">([^<]*)</td>',h):
    t=m.group(1).strip()
    if t in ('—','-'): continue
    mm=re.match(r'(\d+)억\s*([\d,]*)',t)
    avgs.append(int(mm.group(1))*10000+(int(mm.group(2).replace(',','')) if mm.group(2) else 0))
assert len(avgs)==55, len(avgs)
avg=round(sum(avgs)/len(avgs))
kavg='%d억 %s'%(avg//10000, format(avg%10000,','))
old_k=re.search(r'<div class="v" id="k-avg">([^<]*)</div>',h).group(1).strip()
sub1('<div class="v" id="k-avg">%s</div>'%old_k,'<div class="v" id="k-avg">%s</div>'%kavg)

open(p,'w',encoding='utf-8').write(h)
print('ok avg', kavg, 'old', old_k, 'sum', sum(avgs))
