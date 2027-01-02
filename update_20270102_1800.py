# -*- coding: utf-8 -*-
# 2027-01-02 18:00 점검 반영:
#  - 35개 단지 58개 평형 전수 재확인. 직전(15:00) 대비 최저가 하락 0 · 신규 최저가 0 · 최저매물 빠짐(상승) 0
#    (58개 평형 최저가 모두 직전과 동일 — 이매청구 32평 19억 5,000 · 상록수 30평 27억 4,000 · 올림픽훼밀리타운 31평 22억 ·
#     이매동신3단지 37평 20억 · 수서한아름 36평 25억 9,000 유지)
#  - 매물 수 679→680건(+1): 가람 30평 13→14 (신규 2700172460 106동 1/5층 남향 29억 5,000 삼성공인중개사 1곳 확인 27.01.02)
#  - 55개 행 매물평균 단순평균 21억 1,320→21억 1,314(-6만)
#  - 평균·건수 변동 2행: row-28 신정8단지현대성우 25평(avg 12억 2,125→12억 2,063, 32건 유지; 82A 12억 2,920→12억 2,840·82B 동일)
#    · row-112 가람 30평(avg 29억 9,000→29억 8,714, n 13→14)
#  - TOP3 목록 갱신 0행 · TOP3 앵커 중개사 수 변동 0건 · 최저 층 배지 변동 0행 · gap 변동 0행
#    (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 미변경; row-54 아름6단지선경 31평 #2·#3 소개문 원문만 변경 — feat 미반영;
#     row-11 장미1단지코오롱 32평 16/16층 '탑층' 표기 유지)
#  - #chg-box: 새 변동 항목 없음 → 배지만 '직전 점검(15:00) 대비 변동 없음'으로 갱신(목록·접힘 건수 유지: 기본 3건 + 접힘 77건)
#  - 실거래: 하루 1회(09:00) 규칙에 따라 재확인하지 않고 2027-01-02 09:00 값 유지
p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:140])
    h = h.replace(old, new)


def rowblock(rid):
    import re
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:120])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_sub1(rid, old, new):
    global h
    import re
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    i = m.end()
    j = h.index('</details>', i)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:100])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2027-01-02 15:00 KST', 'Last updated: 2027-01-02 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(15:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,320</div>', '<div class="v" id="k-avg">21억 1,314</div>')
sub1('<b id="c-total">679</b>', '<b id="c-total">680</b>')
sub1('58<small>개 평형 · 679건</small>', '58<small>개 평형 · 680건</small>')

# ---------- 평균 변동 1행(row-28: 건수 유지) ----------
set_row('row-28', '<td class="price avg">12억 2,125</td>', '<td class="price avg">12억 2,063</td>')

# ---------- 평균·건수 변동 1행(row-112) ----------
set_row('row-112', '<td class="price avg">29억 9,000</td>', '<td class="price avg">29억 8,714</td>')
set_row('row-112', '<td class="hh n">13건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-112', '">13건 / 496세대</span>', '">14건 / 496세대</span>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
