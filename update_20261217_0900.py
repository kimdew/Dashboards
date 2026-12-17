import re
p='index.html'
h=open(p,encoding='utf-8').read()

def sub1(old,new,cnt=1):
    global h
    n=h.count(old)
    assert n==cnt,(n,old[:120])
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

# 1) Last updated + badge (변동 없음 — 최저가 변동 0, 매물수 -16·평균 변동만)
sub1('Last updated: 2026-12-16 18:00 KST','Last updated: 2026-12-17 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-16 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-16 18:00) 대비 변동 없음</span>')

# 2) 행 평균·건수 (15개 행)
set_avg('row-41','20억 647'); set_cnt('row-41','17건')
set_avg('row-10','15억 1,769'); set_cnt('row-10','13건')
set_avg('row-11','16억 8,000'); set_cnt('row-11','9건')
set_avg('row-17','18억 2,048'); set_cnt('row-17','21건')
set_avg('row-24','16억 1,906'); set_cnt('row-24','16건')
set_avg('row-49','20억 5,250'); set_cnt('row-49','24건')
set_avg('row-53','25억 3,182'); set_cnt('row-53','11건')
set_avg('row-54','22억 2,133'); set_cnt('row-54','15건')
set_avg('row-101','23억 9,778')
set_avg('row-102','31억 6,000')
set_avg('row-103','28억 1,333'); set_cnt('row-103','18건')
set_avg('row-107','25억 688'); set_cnt('row-107','16건')
set_avg('row-110','29억 6,813'); set_cnt('row-110','16건')
set_avg('row-112','30억 1,615'); set_cnt('row-112','13건')
set_avg('row-117','24억 9,059'); set_cnt('row-117','34건')

# 3) 상세 건수
sub1('<span class="v">20건 / 876세대</span>','<span class="v">17건 / 876세대</span>')   # row-41
sub1('<span class="v">14건 / 1,082세대</span>','<span class="v">13건 / 1,082세대</span>') # row-10
sub1('<span class="v">10건 / 1,082세대</span>','<span class="v">9건 / 1,082세대</span>')   # row-11
sub1('<span class="v">25건 / 1,184세대</span>','<span class="v">21건 / 1,184세대</span>') # row-17
sub1('<span class="v">17건 / 2,136세대</span>','<span class="v">16건 / 2,136세대</span>') # row-24
sub1('<span class="v">10건 / 388세대</span>','<span class="v">11건 / 388세대</span>')     # row-53
sub1('<span class="v">19건 / 498세대</span>','<span class="v">18건 / 498세대</span>')     # row-103
sub1('<span class="v">17건 / 570세대</span>','<span class="v">16건 / 570세대</span>')     # row-107
sub1('<span class="v">14건 / 496세대</span>','<span class="v">13건 / 496세대</span>')     # row-112
sub1('<span class="v">35건 / 4,494세대</span>','<span class="v">34건 / 4,494세대</span>') # row-117

# 4) KPI
sub1('<b id="c-total">702</b>','<b id="c-total">686</b>')
sub1('<div class="v" id="k-avg">21억 2,765</div>','<div class="v" id="k-avg">21억 2,685</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 702건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 686건</small></div>')

open(p,'w',encoding='utf-8').write(h)
print('ok')
