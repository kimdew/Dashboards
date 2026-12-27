# -*- coding: utf-8 -*-
# 2026-12-27 12:00 점검 반영: 58개 평형 최저가·평균·건수·TOP3·헤더 모두 09:00과 동일(변동 없음).
#  - 총 실매물 669건 · 55개 행 단순평균 21억 2,008 · 전체 최저 11억 2,000 신정8단지현대성우 25평 — 변동 없음
#  - 단지 헤더 「매매 N개」 35/35 수집 건수와 일치, 09:00 헤더와 동일
#  - 2455 123㎡(37평) 5위(TOP3 밖) 대표매물 1건 확인일만 26.12.17→26.12.16 (대시보드 표시 대상 아님)
#  - 실거래: 2026-12-23 유저 요청(하루 1회 09:00 확인)에 따라 09:00 값 유지
# 변경: Last updated 시각, chg-box 배지(직전 12-27 09:00 대비 변동 없음). .chg-list 추가 없음.
p = 'index.html'
h = open(p, encoding='utf-8').read()
orig = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


sub1('Last updated: 2026-12-27 09:00 KST', 'Last updated: 2026-12-27 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-26 18:00) 대비 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-27 09:00) 대비 변동 없음</span>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig)
