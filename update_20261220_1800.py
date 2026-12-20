p = 'index.html'
h = open(p, encoding='utf-8').read()


def sub1(old, new, cnt=1):
    global h
    n = h.count(old)
    assert n == cnt, (n, old[:120])
    h = h.replace(old, new)


# 변동 없음: 시각·배지만 갱신 (58개 평형 최저가·평균·매물 수·실거래 모두 15:00과 동일)
sub1('Last updated: 2026-12-20 15:00 KST', 'Last updated: 2026-12-20 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-20 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-20 15:00) 대비 변동 없음</span>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
