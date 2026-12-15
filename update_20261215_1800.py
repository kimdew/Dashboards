import re
p='index.html'
h=open(p,encoding='utf-8').read()
def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt,(n,old[:70])
    h=h.replace(old,new)
sub1('Last updated: 2026-12-15 15:00 KST','Last updated: 2026-12-15 18:00 KST')
sub1('<div class="v" id="k-avg">21억 2,768</div>','<div class="v" id="k-avg">21억 2,748</div>')
sub1('<span class="chg-badge">직전 점검(12-15 12:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-15 15:00) 대비 변동 없음</span>')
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
set_avg('row-2','18억 2,167')
set_avg('row-49','20억 5,240')
set_avg('row-113','27억 5,154')
set_avg('row-115','23억 2,889')
open(p,'w',encoding='utf-8').write(h)
print('ok',len(h))
