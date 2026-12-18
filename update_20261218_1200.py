import re
p = 'index.html'
h = open(p, encoding='utf-8').read()


def sub1(old, new, cnt=1):
    global h
    n = h.count(old)
    assert n == cnt, (n, old[:140])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m


def set_avg(rid, old, new):
    global h
    b = rowblock(rid).group(0)
    o = '<td class="price avg">' + old + '<'
    assert b.count(o) == 1, (rid, old)
    h = h.replace(b, b.replace(o, '<td class="price avg">' + new + '<', 1), 1)


def set_cnt(rid, old, new):
    global h
    b = rowblock(rid).group(0)
    o = '<td class="hh n">' + old + '<'
    assert b.count(o) == 1, (rid, old)
    h = h.replace(b, b.replace(o, '<td class="hh n">' + new + '<', 1), 1)


def detail_cnt(rid, old, new):
    global h
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, old, seg.count(old))
    h = h[:i] + seg.replace(old, new) + h[j:]


# 1) 시각·배지
sub1('Last updated: 2026-12-18 09:00 KST', 'Last updated: 2026-12-18 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-17 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-18 09:00) 대비 변동 없음</span>')

# 2) 최저가 동일 · 평균/건수 변동 행
set_avg('row-5', '19억 7,125', '19억 5,875')                                  # 이매삼환 31평
set_avg('row-17', '18억 1,600', '18억 1,300')                                 # 이매한신 25평
set_avg('row-20', '18억 1,304', '18억 1,217')                                 # 아름4 30평
set_avg('row-10', '15억 875', '15억 471'); set_cnt('row-10', '16건', '17건')   # 장미1코오롱 27평
detail_cnt('row-10', '16건 / 1,082세대', '17건 / 1,082세대')
set_avg('row-11', '16억 8,000', '16억 8,200'); set_cnt('row-11', '9건', '10건')  # 장미1코오롱 32평
detail_cnt('row-11', '9건 / 1,082세대', '10건 / 1,082세대')
set_avg('row-23', '14억 9,000', '14억 8,917')                                 # 장미8현대 27평
set_avg('row-26', '18억 1,364', '18억 1,217'); set_cnt('row-26', '22건', '23건')  # 까치롯데,선경 27평
detail_cnt('row-26', '22건 / 1,124세대', '23건 / 1,124세대')
set_avg('row-27', '20억 750', '20억 667'); set_cnt('row-27', '8건', '9건')      # 까치롯데,선경 32평
detail_cnt('row-27', '10건 / 1,124세대', '9건 / 1,124세대')
set_avg('row-39', '18억 3,286', '18억 2,750'); set_cnt('row-39', '7건', '8건')  # 아름1건영 37평
detail_cnt('row-39', '7건 / 706세대', '8건 / 706세대')
set_avg('row-49', '20억 5,250', '20억 5,040'); set_cnt('row-49', '24건', '25건')  # 이매성지 31평
detail_cnt('row-49', '24건 / 168세대', '25건 / 168세대')

# 3) KPI
sub1('<b id="c-total">688</b>', '<b id="c-total">694</b>')
sub1('<div class="v" id="k-avg">21억 2,671</div>', '<div class="v" id="k-avg">21억 2,620</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 688건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 694건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
