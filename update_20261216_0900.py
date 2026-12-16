import re
p='index.html'
h=open(p,encoding='utf-8').read()

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt,(n,old[:80])
    h=h.replace(old,new)

def rowblock(rid):
    m=re.search(r'<tr class="row" [^>]*id="'+rid+r'">.*?</tr>',h,re.S)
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

# 1) Last updated + badge
sub1('Last updated: 2026-12-15 18:00 KST','Last updated: 2026-12-16 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-15 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-15 18:00) 대비 변동 없음</span>')

# 2) rows: 평균·건수
set_avg('row-57','15억 2,000'); set_cnt('row-57','5건')
set_avg('row-24','16억 1,906'); set_cnt('row-24','16건')
set_avg('row-42','23억 6,429'); set_cnt('row-42','7건')
set_avg('row-26','18억 1,500')
set_avg('row-28','12억 1,963')
set_avg('row-108','27억 6,760'); set_cnt('row-108','25건')
set_avg('row-109','26억 3,042'); set_cnt('row-109','24건')
set_avg('row-110','29억 6,118'); set_cnt('row-110','17건')
set_avg('row-112','30억 3,500'); set_cnt('row-112','14건')
set_avg('row-117','24억 7,818'); set_cnt('row-117','33건')
set_avg('row-13','13억 1,000')

# 3) 이매청구 32평 실거래 갱신 (19억 9,000 / 2026.11.23, 3층, 106㎡)
b=rowblock('row-33').group(0)
old_deals=('<td class="deals3"><div class="dline"><b>21억 8,000</b> <span class="dmeta">26.09.01·8층</span></div>'
           '<div class="dline"><b>22억 1,000</b> <span class="dmeta">26.07.14·14층</span></div>'
           '<div class="dline"><b>16억 9,000</b> <span class="out">이상거래</span> <span class="dmeta">26.05.15·7층</span></div></td>')
new_deals=('<td class="deals3"><div class="dline"><b>19억 9,000</b> <span class="dmeta">26.11.23·3층</span></div>'
           '<div class="dline"><b>21억 8,000</b> <span class="dmeta">26.09.01·8층</span></div>'
           '<div class="dline"><b>22억 1,000</b> <span class="dmeta">26.07.14·14층</span></div></td>')
assert old_deals in b
nb=b.replace(old_deals,new_deals,1)
nb=nb.replace('<td class="gap down">-6.9%</td>','<td class="gap up">+2.0%</td>',1)
assert nb!=b
h=h.replace(b,nb,1)

sub1('<span class="k">최근 실거래</span><span class="v">21억 8,000 (2026.09.01, 8층)</span>',
     '<span class="k">최근 실거래</span><span class="v">19억 9,000 (2026.11.23, 3층)</span>')
sub1('<span class="k">최근 3건</span><span class="v">2026.09.01 · 21억 8,000 · 8층</span></div>'
     '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.07.14 · 22억 1,000 · 14층</span></div>'
     '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.05.15 · 16억 9,000 <span class="out">이상거래</span> · 7층</span></div>',
     '<span class="k">최근 3건</span><span class="v">2026.11.23 · 19억 9,000 · 3층</span></div>'
     '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.09.01 · 21억 8,000 · 8층</span></div>'
     '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.07.14 · 22억 1,000 · 14층</span></div>')

# 4) KPI 평균 재계산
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
print('ok', kavg, 'old', old_k, 'sum', sum(avgs))
