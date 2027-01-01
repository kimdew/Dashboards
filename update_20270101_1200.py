# -*- coding: utf-8 -*-
# 2027-01-01 12:00 점검 반영:
#  - 35개 단지 58개 평형 전수 재확인. 직전(09:00) 대비 최저가 하락 0 · 신규 최저가 0 · 최저매물 빠짐 0
#  - 실매물 683건 유지 · 55개 행 매물평균 단순평균 21억 1,355 유지 · 전체 최저 11억 2,000 신정8단지현대성우 25평
#  - TOP3 목록·앵커 중개사 수·층 배지·평균·건수 모두 직전과 동일 (아름6단지선경 31평 #2·#3 소개문 원문만 변경 — feat 미반영)
#  - 실거래: 하루 1회(09:00) 규칙에 따라 재확인하지 않고 2027-01-01 09:00 값 유지
#  -> Last updated 시각과 #chg-box 배지만 갱신
p = 'index.html'
h = open(p, encoding='utf-8').read()
orig = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


sub1('Last updated: 2027-01-01 09:00 KST', 'Last updated: 2027-01-01 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-31 18:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(09:00) 대비 변동 없음</span>')
open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig)
