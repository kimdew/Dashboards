# -*- coding: utf-8 -*-
# 2026-12-25 15:00 점검 반영: 58개 평형 최저가·평균·건수·TOP3·실거래 모두 12:00과 동일(변동 없음).
# 변경: Last updated 시각, chg-box 배지(직전 12:00 대비 변동 없음).
p = 'index.html'
h = open(p, encoding='utf-8').read()
orig = len(h)

def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)

sub1('Last updated: 2026-12-25 12:00 KST', 'Last updated: 2026-12-25 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-25 09:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-25 12:00) 대비 변동 없음</span>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig)
