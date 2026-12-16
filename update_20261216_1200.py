import re
p='index.html'
h=open(p,encoding='utf-8').read()

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt,(n,old[:90])
    h=h.replace(old,new)

def rowblock(rid):
    m=re.search(r'<tr class="row" [^>]*id="'+rid+r'">.*?</tr>',h,re.S)
    assert m,rid
    return m

def set_avg(rid,new):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="price avg">[^<]*<','<td class="price avg">'+new+'<',b,count=1)
    h=h.replace(b,b2,1)

def set_cnt(rid,new):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="hh[^"]*">[^<]*<','<td class="hh n">'+new+'<',b,count=1)
    h=h.replace(b,b2,1)

def set_min(rid,price,flr):
    global h
    b=rowblock(rid).group(0)
    b2=re.sub(r'<td class="price min">[^<]*<span class="flr">[^<]*</span></td>',
              '<td class="price min">'+price+' <span class="flr">'+flr+'</span></td>',b,count=1)
    assert b2!=b,rid
    h=h.replace(b,b2,1)

# 1) Last updated + badge
sub1('Last updated: 2026-12-16 09:00 KST','Last updated: 2026-12-16 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-15 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-16 09:00) 대비 최저가 하락 1건</span>')

# 2) chg-list: prepend 탑경남 27평 하락
new_item=('<li class="chg-item"><a class="nm" href="#row-57">탑경남 27평</a>'
 '<span class="chg-tag down">최저가 하락</span>'
 '<span class="chg-val">14억 6,000 → <b>14억 5,000</b> · 704동 2/16층 동향 90.69㎡ (한마음, 중개사 6곳, 확인 26.12.15 하락)</span>'
 '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-16 12:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n','<ul class="chg-list">\n'+new_item)

# 3) row cells
set_avg('row-2','18억 1,600'); set_cnt('row-2','5건')
set_avg('row-24','16억 2,088'); set_cnt('row-24','17건')
set_avg('row-28','12억 1,741')
set_avg('row-33','21억 667'); set_cnt('row-33','9건')
set_avg('row-42','23억 5,714')
set_min('row-57','14억 5,000','2/16층'); set_avg('row-57','15억 3,000'); set_cnt('row-57','6건')
set_avg('row-101','24억 148'); set_cnt('row-101','27건')
set_avg('row-102','32억'); set_cnt('row-102','10건')
set_avg('row-103','28억 789')
set_avg('row-107','25억 588'); set_cnt('row-107','17건')
set_avg('row-109','26억 2,231'); set_cnt('row-109','26건')
set_avg('row-112','30억 3,357'); set_cnt('row-112','14건')
set_avg('row-115','23억 3,481')

# 4) 탑경남 27평 gap
b=rowblock('row-57').group(0)
nb=b.replace('<td class="gap down">-5.2%</td>','<td class="gap down">-5.8%</td>',1)
assert nb!=b
h=h.replace(b,nb,1)

# 5) 탑경남 27평 상세 TOP3 교체
old_top=('<a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2666532123" target="_blank" rel="noopener">\n'
'              <div class="rank">1</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">14억 6,000</span> <span class="loc">702동 · 3/16층 · 남향</span></div>\n'
'                <div class="feat">샷시·화장실·베란다 포함 전체 올수리 · 급매 · 입주 가능</div>\n'
'                <div class="meta"><span>르네상스공인중개사사무소</span><span>확인 2026.12.07</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2666352025" target="_blank" rel="noopener">\n'
'              <div class="rank g">2</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">14억 9,000</span> <span class="loc">704동 · 2/16층 · 동향</span></div>\n'
'                <div class="feat">샤시포함 올수리 · 이매중 · 주인거주 관리 잘됨 · 입주협의</div>\n'
'                <div class="meta"><span>중개사 6곳</span><span>확인매물</span><span>확인 2026.12.07</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2666300136" target="_blank" rel="noopener">\n'
'              <div class="rank g">3</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">15억 5,000</span> <span class="loc">704동 · 12/16층 · 동향</span></div>\n'
'                <div class="feat">샤시 등 특올수리 · 주인거주 · 전망 좋음 · 입주협의</div>\n'
'                <div class="meta"><span>중개사 4곳</span><span>확인 2026.12.07</span></div>\n'
'              </div>\n'
'            </a></div>')
new_top=('<a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2668149948" target="_blank" rel="noopener">\n'
'              <div class="rank">1</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">14억 5,000</span> <span class="loc">704동 · 2/16층 · 동향</span></div>\n'
'                <div class="feat">샤시포함 올수리 · 이매중 · 주인거주 관리 잘됨 · 입주협의 · 26.12.15 하락</div>\n'
'                <div class="meta"><span>한마음공인중개사사무소</span><span>중개사 6곳</span><span>확인 2026.12.15</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2666532123" target="_blank" rel="noopener">\n'
'              <div class="rank g">2</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">14억 6,000</span> <span class="loc">702동 · 3/16층 · 남향</span></div>\n'
'                <div class="feat">샷시·화장실·베란다 포함 전체 올수리 · 급매 · 입주 가능</div>\n'
'                <div class="meta"><span>르네상스공인중개사사무소</span><span>확인 2026.12.07</span></div>\n'
'              </div>\n'
'            </a>\n'
'                <a class="deal deal-link" href="https://new.land.naver.com/complexes/2872" target="_blank" rel="noopener">\n'
'              <div class="rank g">3</div>\n'
'              <div class="body">\n'
'                <div class="t1"><span class="p">15억</span> <span class="loc">703동 · 14/15층 · 남향</span></div>\n'
'                <div class="feat">확인매물 26.12.16 · 단지 목록에서 확인</div>\n'
'                <div class="meta"><span>확인 2026.12.16</span></div>\n'
'              </div>\n'
'            </a></div>')
sub1(old_top,new_top)

# 6) 상세 매물 수 동기화(건수 변동 행)
sub1('<span class="v">26건 / 645세대</span>','<span class="v">27건 / 645세대</span>')   # row-101 삼익 26평
sub1('<span class="v">9건 / 645세대</span>','<span class="v">10건 / 645세대</span>')     # row-102 삼익 34평
sub1('<span class="v">16건 / 570세대</span>','<span class="v">17건 / 570세대</span>')   # row-107 한솔마을 25평
sub1('<span class="v">24건 / 740세대</span>','<span class="v">26건 / 740세대</span>')   # row-109 상록수 27평
sub1('<span class="v">11건 / 496세대</span>','<span class="v">14건 / 496세대</span>')   # row-112 가람 30평
sub1('<span class="v">29건 / 930세대</span>','<span class="v">27건 / 930세대</span>')   # row-115 푸른마을 25평

# 7) KPI: 실매물 총계 · 표시 평형 · 평균
sub1('<b id="c-total">688</b>','<b id="c-total">693</b>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 688건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 693건</small></div>')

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
