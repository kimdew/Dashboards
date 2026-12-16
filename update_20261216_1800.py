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

# 1) Last updated + badge (변동 없음)
sub1('Last updated: 2026-12-16 15:00 KST','Last updated: 2026-12-16 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-16 12:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-16 15:00) 대비 변동 없음</span>')

# 2) 행 값 갱신
set_avg('row-23','14억 9,360'); set_cnt('row-23','25건')
set_avg('row-101','23억 9,407')
set_avg('row-114','29억 5,286'); set_cnt('row-114','7건')
set_avg('row-117','24억 8,514'); set_cnt('row-117','35건')

# 3) 상세 건수
sub1('<span class="v">24건 / 2,136세대</span>','<span class="v">25건 / 2,136세대</span>')
sub1('<span class="v">6건 / 650세대</span>','<span class="v">7건 / 650세대</span>')
sub1('<span class="v">34건 / 4,494세대</span>','<span class="v">35건 / 4,494세대</span>')

# 4) KPI
sub1('<b id="c-total">699</b>','<b id="c-total">702</b>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 699건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 702건</small></div>')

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
