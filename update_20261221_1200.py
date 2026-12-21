import re

p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:100])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_span(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-21 09:00 KST', 'Last updated: 2026-12-21 12:00 KST')
sub1('<b id="c-total">680</b>', '<b id="c-total">684</b>')
sub1('id="k-avg">21억 2,427<', 'id="k-avg">21억 2,431<')
sub1('개 평형 · 680건', '개 평형 · 684건')
sub1('<span class="chg-badge">직전 점검(12-20 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-21 09:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>')

# ---------- chg-list (newest first) ----------
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-8">장미1단지동부 32평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">16억 3,000 → <b>15억 8,000</b> · 112동 13/16층 동향 106㎡ (대성, 확인 26.12.05; 기존 16억 5,000 매물 7,000만 인하, 장미원 중개사 3곳 신규 2669374062도 15억 8,000)</span>'
    '<span class="chg-diff down">-5,000만</span><span class="chg-time">12-21 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-110">상록수 30평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">27억 → <b>27억 9,000</b> · 203동 중/5층 남향 101㎡ (리치골드, 확인 26.12.15; 직전 최저 204동 중/5층 샘터 27억 매물 소멸)</span>'
    '<span class="chg-diff up">+9,000만</span><span class="chg-time">12-21 12:00 점검</span></li>\n'
)
h = h.replace(anchor, anchor + new_items, 1)

# ---------- row cells ----------
# 장미1단지동부 32평: 최저가 하락 + 평균
set_row('row-8', '<td class="price min">16억 3,000 <span class="flr">12/17층</span></td>',
        '<td class="price min">15억 8,000 <span class="flr">13/16층</span></td>')
set_row('row-8', '<td class="price avg">16억 4,714</td>', '<td class="price avg">16억 2,714</td>')
set_row('row-8', '<td class="gap down">-5.2%</td>', '<td class="gap down">-8.1%</td>')

# 상록수 30평: 최저매물 빠짐(상승) + 평균 + 건수 + gap
set_row('row-110', '<td class="price min">27억 <span class="flr">중/5층</span></td>',
        '<td class="price min">27억 9,000 <span class="flr">중/5층</span></td>')
set_row('row-110', '<td class="price avg">29억 4,059</td>', '<td class="price avg">29억 5,563</td>')
set_row('row-110', '<td class="gap down">-3.6%</td>', '<td class="gap down">-0.4%</td>')
set_row('row-110', '<td class="hh n">17건</td>', '<td class="hh n">16건</td>')

# 평균·건수 변동 행
set_row('row-17', '<td class="price avg">18억 1,000</td>', '<td class="price avg">18억 850</td>')
set_row('row-17', '<td class="hh n">19건</td>', '<td class="hh n">20건</td>')

set_row('row-10', '<td class="price avg">15억 250</td>', '<td class="price avg">15억 59</td>')
set_row('row-10', '<td class="hh n">16건</td>', '<td class="hh n">17건</td>')

set_row('row-24', '<td class="price avg">16억 1,594</td>', '<td class="price avg">16억 1,563</td>')
set_row('row-26', '<td class="price avg">18억 1,087</td>', '<td class="price avg">18억 957</td>')
set_row('row-28', '<td class="price avg">12억 2,375</td>', '<td class="price avg">12억 2,304</td>')

set_row('row-49', '<td class="price avg">20억 4,304</td>', '<td class="price avg">20억 4,625</td>')
set_row('row-49', '<td class="hh n">23건</td>', '<td class="hh n">24건</td>')

set_row('row-54', '<td class="price avg">22억 2,133</td>', '<td class="price avg">22억 2,313</td>')
set_row('row-54', '<td class="hh n">15건</td>', '<td class="hh n">16건</td>')

set_row('row-57', '<td class="price avg">15억 3,000</td>', '<td class="price avg">15억 2,833</td>')

set_row('row-101', '<td class="price avg">23억 8,630</td>', '<td class="price avg">23억 9,036</td>')
set_row('row-101', '<td class="hh n">27건</td>', '<td class="hh n">28건</td>')

set_row('row-103', '<td class="price avg">27억 9,706</td>', '<td class="price avg">28억 235</td>')

# ---------- detail: counts / gap ----------
detail_sub1('row-17', '19건 / 1,184세대', '20건 / 1,184세대')
detail_sub1('row-8', '-9,000 (-5.2%)', '-14,000 (-8.1%)')
detail_sub1('row-10', '16건 / 1,082세대', '17건 / 1,082세대')
detail_sub1('row-49', '23건 / 168세대', '24건 / 168세대')
detail_sub1('row-54', '15건 / 262세대', '16건 / 262세대')
detail_sub1('row-101', '27건 / 645세대', '28건 / 645세대')
detail_sub1('row-110', '<span class="k">최저 호가 − 실거래</span><span class="v">-3.6%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-0.4%</span>')
detail_sub1('row-110', '17건 / 740세대', '16건 / 740세대')

# ---------- TOP3 rebuild ----------
def entry(c, rank, art, price, loc, feat, realtor, places, date):
    rc = '' if rank == 1 else ' g'
    s = ('                <a class="deal deal-link" href="https://new.land.naver.com/complexes/%s?articleNo=%s" target="_blank" rel="noopener">\n'
         '              <div class="rank%s">%d</div>\n'
         '              <div class="body">\n'
         '                <div class="t1"><span class="p">%s</span> <span class="loc">%s</span></div>\n'
         % (c, art, rc, rank, price, loc))
    if feat:
        s += '                <div class="feat">%s</div>\n' % feat
    np = ('<span>중개사%d곳</span>' % places) if places > 1 else ''
    s += ('                <div class="meta"><span>%s</span>%s<span>확인 %s</span></div>\n'
          '              </div>\n'
          '            </a>' % (realtor, np, date))
    return s


# rid: (complexNo, [ (rank, articleNo, price, loc, feat, realtor, places, date), ... ])
UP = {
    'row-17': ('2578', [
        (1, '2667849418', '17억 8,000', '211동 · 3/25층 · 남동향', '추천매물 · 로열동 · 확장올수리 · 광역교통', '금탑공인중개사사무소', 5, '2026.12.14'),
        (2, '2668222092', '17억 8,000', '211동 · 3/25층 · 남동향', '조용한동 · 확장수리 · 전망 · 입주물건', '한신공인중개사사무소', 1, '2026.12.15'),
        (3, '2668932438', '17억 8,000', '211동 · 3/25층 · 남동향', '방3 · 확장올수리 · 초중고 인접 · 교통·생활인프라 최고', '엘리트공인중개사사무소', 8, '2026.12.18'),
    ]),
    'row-8': ('2198', [
        (1, '2666071410', '15억 8,000', '112동 · 13/16층 · 동향', '정상입주 · 기본', '대성공인중개사사무소', 1, '2026.12.05'),
        (2, '2669374062', '15억 8,000', '112동 · 13/16층 · 동향', '입주매물 · 초역세권 · 주차편리 · 전망', '장미원공인중개사사무소', 3, '2026.12.21'),
        (3, '2667032674', '16억 3,000', '114동 · 12/17층 · 남향', '예전올수리 · 주인거주', '대성공인중개사사무소', 3, '2026.12.10'),
    ]),
    'row-10': ('2217', [
        (1, '2669157355', '14억 5,000', '126동 · 2/15층 · 남향', '급매 · 샷시포함 전체올수리 · 2월 중순부터', '대성공인중개사사무소', 2, '2026.12.19'),
        (2, '2668514334', '14억 7,000', '132동 · 14/14층 · 남향', '화장실2개 · 탑층 · 입주협의 · 올수리', '대성공인중개사사무소', 1, '2026.12.17'),
        (3, '2668868339', '14억 7,000', '132동 · 고/14층 · 남향', '화장실2개 · 올수리 · 입주협의', '포도공인중개사사무소', 2, '2026.12.18'),
    ]),
    'row-24': ('2229', [
        (1, '2663320234', '15억 7,000', '834동 · 2/15층 · 남향', '부분수리 · 정남향 · 역세권', '포도공인중개사사무소', 1, '2026.11.21'),
        (2, '2668026438', '15억 7,000', '834동 · 2/15층 · 남향', '야탑역세권 · 남향 · 주인거주 · 부분수리', '한빛공인중개사사무소', 1, '2026.12.14'),
        (3, '2664319705', '15억 8,000', '834동 · 2/15층 · 남향', '부분수리 · 남향 · 야탑역 도보 5분', '신현대공인중개사사무소', 1, '2026.11.26'),
    ]),
    'row-26': ('2591', [
        (1, '2669123179', '17억 2,000', '408동 · 1/16층 · 남향', '27P · 방3 · 남향 · 주인 완벽특올수리', '유명공인중개사사무소', 9, '2026.12.19'),
        (2, '2664297263', '17억 7,000', '413동 · 16/16층 · 남향', '남향 · 정상입주 · 주인거주', '건영공인중개사사무소', 2, '2026.11.26'),
        (3, '2665707733', '17억 7,000', '413동 · 16/16층 · 남향', '정상입주 · 전망좋음 · 남향 · 미금역', '신원공인중개사사무소', 2, '2026.12.03'),
    ]),
    'row-28': ('3748', [
        (1, '2668352502', '11억 2,000', '802동 · 1/20층 · 남동향', '샷시 제외 5년전 올수리 · 방1 거실확장 · 수지구청역', '가나안공인중개사사무소', 3, '2026.12.16'),
        (2, '2666835940', '11억 5,000', '813동 · 1/20층 · 남동향', '정원뷰 · 거실·방2개 확장 · 올수리 · 세안고', 'LG공인중개사사무소', 1, '2026.12.08'),
        (3, '2668414437', '11억 5,000', '809동 · 3/20층 · 남동향', '입주일협의 · 조용한집 · 관리비저렴 · 신분당선 역세권', '믿음공인중개사사무소', 1, '2026.12.16'),
    ]),
    'row-54': ('2415', [
        (1, '2665914382', '20억 3,000', '604동 · 9/9층 · 동향', '', '문화공인중개사사무소', 1, '2026.12.04'),
        (2, '2668292048', '20억 3,000', '604동 · 9/9층 · 동향', '앞뒤 조망좋음 · 세안고 · 추천매물 · GTX·경강선 초역세', '풍림공인중개사사무소', 1, '2026.12.15'),
        (3, '2668430975', '20억 3,000', '604동 · 9/9층 · 동향', 'GTX 초역세권 · 앞뒤 트인전망 · 추천매물', '효성공인중개사사무소', 1, '2026.12.16'),
    ]),
    'row-103': ('696', [
        (1, '2668448781', '26억 7,000', '104동 · 중/11층 · 남향', '재건축 추진 · 급매물 · 컨디션 · 투자추천', '현대제일공인중개사사무소', 1, '2026.12.16'),
        (2, '2668090438', '26억 8,000', '104동 · 중/11층 · 남향', '주인사정 · 초급매 · 올수리집 · 선점하세요', '황금공인중개사사무소', 1, '2026.12.15'),
        (3, '2668192784', '26억 9,000', '103동 · 3/11층 · 남향', '36P 급매추천 · 초역세권 · 로얄동 · 재건축진행중', '강남수서부동산중개사무소', 3, '2026.12.15'),
    ]),
    'row-110': ('868', [
        (1, '2668251800', '27억 9,000', '203동 · 중/5층 · 남향', '내부깔끔 · 지분 많은 단지 · 대지지분 좋은 매물', '리치골드공인중개사사무소', 1, '2026.12.15'),
        (2, '2666439369', '28억', '203동 · 1/5층 · 남향', '31 급매 · 주인직매물 · 초역세권 · 입주매물', '동원공인중개사사무소', 1, '2026.12.07'),
        (3, '2669070227', '28억', '203동 · 1/5층 · 남향', '31 집주인매물 · 입주일조정 · 재건축추진', '샘터공인중개사사무소', 10, '2026.12.19'),
    ]),
    'row-5': ('2510', [
        (1, '2669317128', '18억 5,000', '1107동 · 7/20층 · 동향', '32 급매 · 협의 · 2차정비구역지정 · 확장올수리', '뱅크공인중개사사무소', 5, '2026.12.21'),
        (2, '2665272144', '19억', '1102동 · 저/17층 · 동향', '32 정상입주 · 올수리 · 동향', '이매촌삼성공인중개사사무소', 6, '2026.12.01'),
        (3, '2669035068', '19억', '1107동 · 8/20층 · 동향', '확장올수리 · 2월 입주가능 · 전망 · 주차넉넉', '삼환공인중개사사무소', 1, '2026.12.19'),
    ]),
    'row-106': ('107799', [
        (1, '2667296552', '23억 5,000', '105동 · 중/15층 · 남향', '', '포스코공인중개사사무소', 1, '2026.12.10'),
        (2, '2669283156', '23억 5,000', '105동 · 저/15층 · 남향', '34P · 대모산 숲세권 · 조용하고 깨끗 · 입주협의', '강남데시앙공인중개사', 1, '2026.12.21'),
        (3, '2669395551', '23억 5,000', '106동 · 저/12층 · 남향', '34 거실뷰좋고 선호도좋은 구조 · 관리잘됨', '포스코공인중개사사무소', 1, '2026.12.21'),
    ]),
    'row-117': ('610', [
        (1, '2669325392', '22억 8,000', '102동 · 중/15층 · 남향', '무주택 매수 가능 · 29년 5월 만기 · 월세 · 근저당 가능 (104A)', '오륜월드공인중개사사무소', 17, '2026.12.21'),
        (2, '2668437959', '23억 5,000', '110동 · 중/15층 · 남향', '32B · 일부 확장 · 밝고 깨끗 · 입주일 협의 (103B)', '부동산맥공인중개사사무소', 1, '2026.12.16'),
        (3, '2668984747', '23억 5,000', '102동 · 저/15층 · 남향', '32A · 인기타입 · 로얄동 · 세안고 매수 (104A)', '오륜월드공인중개사사무소', 12, '2026.12.18'),
    ]),
}

BLOCK = re.compile(r'<tr class="row"[^>]*id="(row-\d+)".*?</tr>\s*<tr class="static-det".*?</tr>', re.S)
TOP = re.compile(r'(<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n)(.*?)(\n              </div>\n              <div class="box">\n                <h4><span class="bar"></span>실거래 · 시세</h4>)', re.S)

for m in list(BLOCK.finditer(h)):
    rid = m.group(1)
    if rid not in UP:
        continue
    c, tops = UP[rid]
    b = m.group(0)
    entries = '\n'.join(entry(c, *t) for t in tops)
    b2, n4 = TOP.subn(lambda mm: mm.group(1) + entries + mm.group(3), b, count=1)
    assert n4 == 1, rid
    h = h.replace(b, b2, 1)

# ---------- row-57 (탑경남 27평): old-format TOP3 block ----------
old57 = ('<a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2668149948" target="_blank" rel="noopener">\n'
         '              <div class="rank">1</div>\n'
         '              <div class="body">\n'
         '                <div class="t1"><span class="p">14억 5,000</span> <span class="loc">704동 · 2/16층 · 동향</span></div>\n'
         '                <div class="feat">샤시포함 올수리 · 이매중 · 주인거주 관리 잘됨 · 입주협의 · 26.12.15 하락</div>\n'
         '                <div class="meta"><span>한마음공인중개사사무소</span><span>중개사 6곳</span><span>확인 2026.12.15</span></div>\n'
         '              </div>\n'
         '            </a>\n'
         '                <a class="deal deal-link" href="https://new.land.naver.com/complexes/2872?articleNo=2666532123" target="_blank" rel="noopener">\n'
         '              <div class="rank g">2</div>\n'
         '              <div class="body">\n'
         '                <div class="t1"><span class="p">14억 6,000</span> <span class="loc">702동 · 3/16층 · 남향</span></div>\n'
         '                <div class="feat">샷시·화장실·베란다 포함 전체 올수리 · 급매 · 입주 가능</div>\n'
         '                <div class="meta"><span>르네상스공인중개사사무소</span><span>확인 2026.12.07</span></div>\n'
         '              </div>\n'
         '            </a>\n'
         '                <a class="deal deal-link" href="https://new.land.naver.com/complexes/2872" target="_blank" rel="noopener">\n'
         '              <div class="rank g">3</div>\n'
         '              <div class="body">\n'
         '                <div class="t1"><span class="p">15억</span> <span class="loc">703동 · 14/15층 · 남향</span></div>\n'
         '                <div class="feat">확인매물 26.12.16 · 단지 목록에서 확인</div>\n'
         '                <div class="meta"><span>확인 2026.12.16</span></div>\n'
         '              </div>\n'
         '            </a></div>')
new57 = '\n'.join(entry('2872', *t) for t in [
    (1, '2669306804', '14억 5,000', '704동 · 2/16층 · 동향', '샷시포함 올수리 · 정상입주 · 이매중학군 · 야탑역세권', '명문공인중개사사무소', 5, '2026.12.21'),
    (2, '2669363181', '14억 5,000', '702동 · 3/16층 · 남향', '급매 · 입주가능 · 샷시·화장실·베란다 포함 전체 올수리', '르네상스공인중개사사무소', 1, '2026.12.21'),
    (3, '2664869910', '15억 5,000', '703동 · 1/15층 · 남향', '남향 · 올수리 · 샷시포함 · 일조권 좋음 · 이매중학군', '벽산공인중개사사무소', 1, '2026.11.30'),
]) + '</div>'
assert h.count(old57) == 1
h = h.replace(old57, new57, 1)

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
