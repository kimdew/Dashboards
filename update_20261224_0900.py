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
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    i = m.end()
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


ANCHOR_TPL = '''<a class="deal deal-link" href="https://new.land.naver.com/complexes/{c}?articleNo={art}" target="_blank" rel="noopener">
              <div class="rank{rk}">{rank}</div>
              <div class="body">
                <div class="t1"><span class="p">{price}</span> <span class="loc">{loc}</span></div>
                <div class="feat">{feat}</div>
                <div class="meta">{meta}</div>
              </div>
            </a>'''


def anchor(c, art, rank, price, loc, feat, metas):
    rk = '' if rank == 1 else ' g'
    meta = ''.join('<span>' + m + '</span>' for m in metas)
    return ANCHOR_TPL.format(c=c, art=art, rk=rk, rank=rank, price=price, loc=loc, feat=feat, meta=meta)


def set_top(rid, anchors, new_n=None):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    m = re.search(r'최저가 매물 TOP (\d+)</h4>', seg)
    assert m, rid
    k = m.start()
    if new_n is not None and int(m.group(1)) != new_n:
        seg = seg[:m.start()] + '최저가 매물 TOP %d</h4>' % new_n + seg[m.end():]
    k = seg.index('최저가 매물 TOP ')
    after = seg[k:]
    a0 = after.index('<a class="deal deal-link"')
    box = after.index('<div class="box">', a0)
    block = after[a0:box]
    mm = re.search(r'<a class="deal deal-link".*</a>', block, re.S)
    assert mm, rid
    trail = block[mm.end():]
    new_block = '\n                '.join(anchors) + trail
    new_seg = seg[:k] + after[:a0] + new_block + after[box:]
    h = h[:i] + new_seg + h[j:]


def pk(v):
    eok, man = divmod(v, 10000)
    return ('%d억' % eok) if man == 0 else ('%d억 %s' % (eok, format(man, ',')))


def meta(rn, rc, cf):
    ms = [rn]
    if rc > 1:
        ms.append('중개사%d곳' % rc)
    ms.append('확인 %s.%s.%s' % (cf[:4], cf[4:6], cf[6:8]))
    return ms


def feat(s):
    return re.sub(r'\s+', ' ', s.replace(',', ' · ')).strip()


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-23 18:00 KST', 'Last updated: 2026-12-24 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-23 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-23 18:00) 대비 최저매물 빠짐(상승) 1건</span>')
sub1('<b id="c-total">696</b>', '<b id="c-total">685</b>')
sub1('<div class="v" id="k-avg">21억 2,192</div>', '<div class="v" id="k-avg">21억 2,330</div>')
sub1('58<small>개 평형 · 696건</small>', '58<small>개 평형 · 685건</small>')

chg_new = (
    '<li class="chg-item"><a class="nm" href="#row-45">이매동신3단지 37평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">21억 → <b>22억</b> · 302동 5/12층 동향 124.14㎡ (청구공인중개사 사무소, 확인 26.12.23; '
    '직전 최저 302동 5/12층 남향 바른공인중개사사무소 21억 매물이 목록에서 사라져 최저가 22억으로 상승, 매물 2→1건)</span>'
    '<span class="chg-diff up">+1억</span><span class="chg-time">12-24 09:00 점검</span></li>\n'
)
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + chg_new)

# ---------- row-45 이매동신3단지 37평: 21억 → 22억 (+1억), 최저매물 빠짐, 매물 2→1건 ----------
set_row('row-45', '<td class="price min">21억 <span class="flr">5/12층</span></td>',
        '<td class="price min">22억 <span class="flr">5/12층</span></td>')
set_row('row-45', '<td class="price avg">21억 5,000</td>', '<td class="price avg">22억</td>')
set_row('row-45', '<td class="gap up">+2.4%</td>', '<td class="gap up">+7.3%</td>')
set_row('row-45', '<td class="hh n">2건</td>', '<td class="hh n">1건</td>')
detail_sub1('row-45', '2건 / 460세대', '1건 / 460세대')
set_top('row-45', [
    anchor('2466', '2669908785', 1, '22억', '302동 · 5/12층 · 동향',
           '올수리깨끗 · 방4화2 · 산전망 · 초중고인접 · 인프라편리',
           ['청구공인중개사 사무소', '확인 2026.12.23']),
], new_n=1)

# ---------- 평균·건수 변동 행 ----------
# row-20 아름4단지두산삼호 30평: 평균 18억 1,318 → 18억 1,364
set_row('row-20', '<td class="price avg">18억 1,318</td>', '<td class="price avg">18억 1,364</td>')

# row-7 장미1단지동부 26평: 평균 15억 2,100 → 15억 2,333, 10→9건
set_row('row-7', '<td class="price avg">15억 2,100</td>', '<td class="price avg">15억 2,333</td>')
set_row('row-7', '<td class="hh n">10건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-7', '10건 / 1,134세대', '9건 / 1,134세대')

# row-11 장미1단지코오롱 32평: 평균 16억 7,889 → 16억 9,000, 9→8건
set_row('row-11', '<td class="price avg">16억 7,889</td>', '<td class="price avg">16억 9,000</td>')
set_row('row-11', '<td class="hh n">9건</td>', '<td class="hh n">8건</td>')
detail_sub1('row-11', '9건 / 1,082세대', '8건 / 1,082세대')

# row-33 이매청구 32평: 평균 20억 8,900 → 20억 9,556, 10→9건
set_row('row-33', '<td class="price avg">20억 8,900</td>', '<td class="price avg">20억 9,556</td>')
set_row('row-33', '<td class="hh n">10건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-33', '10건 / 710세대', '9건 / 710세대')

# row-35 이매청구 37평: 평균 22억 9,400 → 22억 9,250, 5→4건
set_row('row-35', '<td class="price avg">22억 9,400</td>', '<td class="price avg">22억 9,250</td>')
set_row('row-35', '<td class="hh n">5건</td>', '<td class="hh n">4건</td>')
detail_sub1('row-35', '5건 / 710세대', '4건 / 710세대')

# row-38 이매진흥 37평: 평균 22억 600 → 22억 2,000, 5→4건
set_row('row-38', '<td class="price avg">22억 600</td>', '<td class="price avg">22억 2,000</td>')
set_row('row-38', '<td class="hh n">5건</td>', '<td class="hh n">4건</td>')
detail_sub1('row-38', '5건 / 828세대', '4건 / 828세대')

# row-49 이매성지 31평: 평균 20억 5,040 → 20억 5,458, 25→24건
set_row('row-49', '<td class="price avg">20억 5,040</td>', '<td class="price avg">20억 5,458</td>')
set_row('row-49', '<td class="hh n">25건</td>', '<td class="hh n">24건</td>')
detail_sub1('row-49', '25건 / 168세대', '24건 / 168세대')

# row-104 강남데시앙포레 25평: 평균 22억 5,857 → 22억 5,150, 21→20건
set_row('row-104', '<td class="price avg">22억 5,857</td>', '<td class="price avg">22억 5,150</td>')
set_row('row-104', '<td class="hh n">21건</td>', '<td class="hh n">20건</td>')
detail_sub1('row-104', '21건 / 787세대', '20건 / 787세대')

# row-115 푸른마을 25평: 평균 23억 1,893 → 23억 2,115, 28→26건
set_row('row-115', '<td class="price avg">23억 1,893</td>', '<td class="price avg">23억 2,115</td>')
set_row('row-115', '<td class="hh n">28건</td>', '<td class="hh n">26건</td>')
detail_sub1('row-115', '28건 / 930세대', '26건 / 930세대')

# row-117 올림픽훼밀리타운 31평: 평균 24억 9,176 → 24억 8,546, 34→33건 (104A 19→18건)
set_row('row-117', '<td class="price avg">24억 9,176</td>', '<td class="price avg">24억 8,546</td>')
set_row('row-117', '<td class="hh n">34건</td>', '<td class="hh n">33건</td>')
detail_sub1('row-117', '34건 / 4,494세대', '33건 / 4,494세대')
detail_sub1('row-117', '104A(19건·최저 22억 8,000)', '104A(18건·최저 22억 8,000)')

# ---------- TOP3 갱신 (대표 매물·최저가 동일가 구성 변경) ----------
set_top('row-20', [
    anchor('2392', '2665927414', 1, '17억 6,000', '417동 · 1/10층 · 동향',
           '주인거주 · 내부 정갈하게 관리 · 초품아 · 앞뷰 환함 · 정상',
           meta('분당하나공인중개사사무소', 1, '20261204')),
    anchor('2392', '2669847887', 2, '17억 6,000', '417동 · 1/10층 · 동향',
           '샷시포함 내부올수리 · 틔인뷰 · 정상입주',
           meta('월드공인중개사사무소', 7, '20261223')),
    anchor('2392', '2668276764', 3, '17억 9,000', '423동 · 7/10층 · 동향',
           '31 · 약수리 · 6.3억 세안고 27년 8월 · 전망트임 · 초품아',
           meta('현대공인중개사사무소', 2, '20261215')),
])

set_top('row-7', [
    anchor('2198', '2667451355', 1, '15억', '139동 · 1/13층 · 남향',
           '입주매물 · 특올수리 · 야탑초역세권 · 아이키우기 좋아요',
           meta('부원공인중개사사무소', 1, '20261211')),
    anchor('2198', '2668257909', 2, '15억', '133동 · 14/14층 · 남향',
           '27 · 방3 · 기본수리됨 깨끗 · 정상',
           meta('동부공인중개사사무소', 2, '20261215')),
    anchor('2198', '2668780204', 3, '15억', '135동 · 저/14층 · 남향',
           '야탑역세권 · 초품아 · 따스한 정남향 · 샷시포함 올수리',
           meta('판교스타공인중개사사무소', 1, '20261217')),
])

set_top('row-11', [
    anchor('2217', '2669921175', 1, '15억 9,000', '125동 · 16/16층 · 남향',
           '32 급매 · 탑층 환한집 · 잔금 전 수리 가능',
           meta('장미야탑부동산공인중개사사무소', 7, '20261223')),
    anchor('2217', '2664019917', 2, '16억 8,000', '116동 · 12/16층 · 남향',
           '32 남향 올수리 · 로얄동 · 가격조율가 · 하시입주',
           meta('장미원공인중개사사무소', 1, '20261125')),
    anchor('2217', '2669430925', 3, '16억 8,000', '116동 · 12/16층 · 남향',
           '정남향 · 조정가 · 내부올수리 · 하시입주',
           meta('미래공인중개사사무소', 4, '20261221')),
])

set_top('row-33', [
    anchor('2555', '2665731038', 1, '20억 3,000', '608동 · 10/14층 · 남향',
           '세대깨끗 · 전체확장 · 28년 7월 · 초품아 · 이매역 · 인프라 · 주차',
           meta('이매연세공인중개사사무소', 4, '20261203')),
    anchor('2555', '2668465985', 2, '20억 3,000', '608동 · 10/14층 · 남향',
           '33 급매 · 세안고매매 28년 7월 · 초중고인접 · 이매역세권',
           meta('금탑공인중개사사무소', 1, '20261216')),
    anchor('2555', '2667491140', 3, '20억 5,000', '613동 · 1/16층 · 남향',
           '확장 및 샷시포함 주인올수리 · 입주협의 · 정남향 · 초품아',
           meta('청구공인중개사 사무소', 1, '20261211')),
])

set_top('row-35', [
    anchor('2555', '2669551991', 1, '22억 9,000', '606동 · 9/17층 · 남서향',
           '이매동 최근 호텔급 특올수리 · 시스템에어컨 다섯 개 설치',
           meta('강남공인중개사사무소', 2, '20261222')),
    anchor('2555', '2669611601', 2, '22억 9,000', '606동 · 9/17층 · 남서향',
           '38 샷시포함 확장특올수리 · 용적률 우수 · 단지내 초등학교',
           meta('명성공인중개사사무소', 1, '20261222')),
    anchor('2555', '2669709932', 3, '22억 9,000', '606동 · 9/17층 · 남서향',
           '최근 샷시포함 특올수리 · 시스템에어컨 5대 · 입주협의 · 초중고인접',
           meta('청구공인중개사 사무소', 3, '20261222')),
])

set_top('row-38', [
    anchor('2537', '2666782653', 1, '21억 5,000', '807동 · 14/20층 · 남향',
           '급매 · 샷시포함 확장올수리 · 정상 또는 세안고 2029.2',
           meta('신한공인중개사사무소', 2, '20261208')),
    anchor('2537', '2668900595', 2, '21억 5,000', '807동 · 14/20층 · 남향',
           '급매 · 샷시포함 확장올수리 · 정상 또는 세안고 2027.2 · 이매초',
           meta('홈피아공인중개사 사무소', 2, '20261218')),
    anchor('2537', '2667722060', 3, '22억 9,000', '807동 · 18/20층 · 남향',
           '추천 · 막힘없는 뷰맛집 · 올수리 초역세권 · 이매초 · 주인',
           meta('길부동산중개', 1, '20261212')),
])

open(p, 'w', encoding='utf-8').write(h)
print('updated', orig_len, '->', len(h))
