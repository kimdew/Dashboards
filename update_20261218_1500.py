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


def detail_cnt(old, new):
    global h
    assert h.count(old) == 1, (old, h.count(old))
    h = h.replace(old, new, 1)


# 1) 시각·배지
sub1('Last updated: 2026-12-18 12:00 KST', 'Last updated: 2026-12-18 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-18 09:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-18 12:00) 대비 변동 없음</span>')

# 2) 최저가 동일 · 평균/건수 변동 행
set_avg('row-8', '16억 4,714', '16억 5,000'); set_cnt('row-8', '7건', '6건')      # 장미1단지동부 32평
detail_cnt('7건 / 1,134세대', '6건 / 1,134세대')
set_avg('row-24', '16억 1,906', '16억 1,594')                                    # 장미8단지현대 30평
set_avg('row-26', '18억 1,217', '18억 1,087')                                    # 까치롯데,선경 27평
set_avg('row-104', '22억 5,111', '22억 4,316'); set_cnt('row-104', '18건', '19건')  # 강남데시앙포레 25평
detail_cnt('18건 / 787세대', '19건 / 787세대')
set_avg('row-112', '30억 1,538', '30억 1,917'); set_cnt('row-112', '13건', '12건')  # 가람 30평
detail_cnt('13건 / 496세대', '12건 / 496세대')
set_avg('row-117', '24억 9,667', '24억 9,236'); set_cnt('row-117', '33건', '34건')  # 올림픽훼밀리타운 31평
detail_cnt('33건 / 4,494세대', '34건 / 4,494세대')

# 3) KPI (실매물 694건 유지 · 평균만)
sub1('<div class="v" id="k-avg">21억 2,620</div>', '<div class="v" id="k-avg">21억 2,602</div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
