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


def set_top3(rid, anchors):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index('최저가 매물 TOP 3</h4>')
    after = seg[k:]
    a0 = after.index('<a class="deal deal-link"')
    box = after.index('<div class="box">', a0)
    block = after[a0:box]
    m = re.search(r'<a class="deal deal-link".*</a>', block, re.S)
    assert m, rid
    trail = block[m.end():]
    new_block = '\n                '.join(anchors) + trail
    new_seg = seg[:k] + after[:a0] + new_block + after[box:]
    h = h[:i] + new_seg + h[j:]


def old_anchors(rid):
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index('최저가 매물 TOP 3</h4>')
    after = seg[k:]
    a0 = after.index('<a class="deal deal-link"')
    box = after.index('<div class="box">', a0)
    return re.findall(r'<a class="deal deal-link".*?</a>', after[a0:box], re.S)


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-23 09:00 KST', 'Last updated: 2026-12-23 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-22 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-23 09:00) 대비 최저가 하락 2건</span>')
sub1('<b id="c-total">684</b>', '<b id="c-total">694</b>')
sub1('<div class="v" id="k-avg">21억 2,246</div>', '<div class="v" id="k-avg">21억 2,205</div>')
sub1('58<small>개 평형 · 684건</small>', '58<small>개 평형 · 694건</small>')

# chg-list: 12-23 12:00 최저가 하락 2건을 맨 앞에 추가
chg_new = (
    '<li class="chg-item"><a class="nm" href="#row-2">이매삼성 27평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">17억 9,000 → <b>17억</b> · 1003동 1/14층 남향 91㎡ (삼환공인중개사사무소, 확인 26.12.23 신규; '
    '샷시포함올수리·정상입주·남향 로얄동, 매물 5→6건, 직전 최저 1017동 3/13층 이매촌삼성 17억 9,000은 2위)</span>'
    '<span class="chg-diff down">-9,000만</span><span class="chg-time">12-23 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-58">탑경남 32평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">17억 3,000 → <b>16억 5,000</b> · 706동 4/16층 동향 106.15㎡ (경남아너스빌공인중개사사무소, 확인 26.12.23 신규; '
    '이매 학군·수리 깨끗·전세 6.5억 승계·28.02.24 만기, 매물 4→5건, 직전 최저 706동 7/16층 명문 17억 3,000은 2위)</span>'
    '<span class="chg-diff down">-8,000만</span><span class="chg-time">12-23 12:00 점검</span></li>\n'
)
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + chg_new)

# ---------- row-2 이매삼성 27평: 17억 9,000 → 17억 (-9,000만), 신규 매물 2669835165 ----------
set_row('row-2', '<td class="price min">17억 9,000 <span class="flr">3/13층</span></td>',
        '<td class="price min">17억 <span class="flr">1/14층</span></td>')
set_row('row-2', '<td class="price avg">18억 800</td>', '<td class="price avg">17억 9,000</td>')
set_row('row-2', '<td class="gap up">+8.5%</td>', '<td class="gap up">+3.0%</td>')
set_row('row-2', '<td class="hh n">5건</td>', '<td class="hh n">6건</td>')
detail_sub1('row-2', '<span class="k">최저 호가 − 실거래</span><span class="v">1억 4,000 (+8.5%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">5,000 (+3.0%)</span>')
detail_sub1('row-2', '5건 / 1,162세대', '6건 / 1,162세대')
set_top3('row-2', [
    anchor('2493', '2669835165', 1, '17억', '1003동 · 1/14층 · 남향',
           '샷시포함올수리 · 정상입주 · 남향 로얄동',
           ['삼환공인중개사사무소', '확인 2026.12.23']),
    anchor('2493', '2669823935', 2, '17억 9,000', '1017동 · 3/13층 · 남향',
           '특별정비 27 · 남향 · 확장샷시 최근특올수리 · 입주',
           ['이매촌삼성공인중개사사무소', '중개사16곳', '확인 2026.12.23']),
    anchor('2493', '2666178465', 3, '18억', '1008동 · 중/13층 · 동향',
           '입주 가능 · 공동 환영 · 전망 좋고 따뜻한 집',
           ['시계 부동산 중개법인 주식회사', '확인 2026.12.05']),
])

# ---------- row-58 탑경남 32평: 17억 3,000 → 16억 5,000 (-8,000만), 신규 매물 2669755529 ----------
set_row('row-58', '<td class="price min">17억 3,000 <span class="flr">7/16층</span></td>',
        '<td class="price min">16억 5,000 <span class="flr">4/16층</span></td>')
set_row('row-58', '<td class="price avg">17억 7,000</td>', '<td class="price avg">17억 4,600</td>')
set_row('row-58', '<td class="gap up">+19.3%</td>', '<td class="gap up">+13.8%</td>')
set_row('row-58', '<td class="hh n">4건</td>', '<td class="hh n">5건</td>')
detail_sub1('row-58', '<span class="k">최저 호가 − 실거래</span><span class="v">2억 8,000 (+19.3%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">2억 (+13.8%)</span>')
detail_sub1('row-58', '4건 / 64세대', '5건 / 64세대')
detail_sub1('row-58', '최저 호가 17억 3,000이 시세(14억~15억 7,000)보다 10~24% 높아',
            '최저 호가 16억 5,000이 시세(14억~15억 7,000)보다 5~18% 높아')
set_top3('row-58', [
    anchor('2872', '2669755529', 1, '16억 5,000', '706동 · 4/16층 · 동향',
           '이매 학군 · 수리 깨끗 · 전세 6.5억 승계 · 28년 2월 24일 만기',
           ['경남아너스빌공인중개사사무소', '확인 2026.12.23']),
    anchor('2872', '2666886281', 2, '17억 3,000', '706동 · 7/16층 · 동향',
           '내부올수리 · 방확장 · 이매중학군 · 정상입주 · 야탑역세권 · 돌마초 · 도서관 인접',
           ['명문공인중개사사무소', '중개사6곳', '확인 2026.12.09']),
    anchor('2872', '2666646638', 3, '17억 5,000', '706동 · 중/16층 · 동향',
           '최근수리 · 정상입주 · 이매중학군',
           ['이매촌삼성공인중개사사무소', '확인 2026.12.08']),
])

# ---------- 평균·건수 변동 행 ----------
set_row('row-10', '<td class="price avg">14억 9,625</td>', '<td class="price avg">14억 9,000</td>')
set_row('row-24', '<td class="price avg">16억 1,733</td>', '<td class="price avg">16억 1,700</td>')
set_row('row-28', '<td class="price avg">12억 2,304</td>', '<td class="price avg">12억 2,328</td>')
set_row('row-28', '<td class="hh n">28건</td>', '<td class="hh n">29건</td>')
detail_sub1('row-28', '28건 / 1,239세대', '29건 / 1,239세대')

set_row('row-106', '<td class="price avg">25억 857</td>', '<td class="price avg">25억 3,500</td>')
set_row('row-106', '<td class="hh n">7건</td>', '<td class="hh n">6건</td>')
detail_sub1('row-106', '7건 / 787세대', '6건 / 787세대')

set_row('row-107', '<td class="price avg">25억 1,250</td>', '<td class="price avg">25억 1,357</td>')
set_row('row-107', '<td class="hh n">12건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-107', '12건 / 570세대', '14건 / 570세대')

set_row('row-108', '<td class="price avg">27억 5,667</td>', '<td class="price avg">27억 6,833</td>')
set_row('row-108', '<td class="hh n">21건</td>', '<td class="hh n">24건</td>')
detail_sub1('row-108', '21건 / 570세대', '24건 / 570세대')

set_row('row-109', '<td class="price avg">26억 1,929</td>', '<td class="price avg">26억 1,821</td>')
set_row('row-110', '<td class="price avg">29억 5,563</td>', '<td class="price avg">29억 4,938</td>')

# ---------- row-114 목련타운 36평: 최저가 동일(28억 8,000) 대표 매물 교체(삼우 → 한솔 신규) → TOP3 갱신 ----------
set_top3('row-114', [
    anchor('979', '2669856605', 1, '28억 8,000', '109동 · 7/15층 · 남향',
           '대모산 전망 · 확장 올수리 · 조건협의',
           ['한솔공인중개사사무소', '중개사2곳', '확인 2026.12.23']),
    anchor('979', '2669692174', 2, '28억 9,000', '109동 · 중/15층 · 남향',
           '로얄동 · 잘 관리되어 내부 컨디션 깔끔',
           ['한솔공인중개사사무소', '확인 2026.12.22']),
    anchor('979', '2669167224', 3, '29억', '109동 · 고/15층 · 남향',
           '주인직매물 · 정남향 · 전망 좋은 고층 · 확장 · 화장실 수리 등 인테리어 깔끔',
           ['단지내더샵공인중개사사무소', '중개사11곳', '확인 2026.12.19']),
])

# ---------- row-115 푸른마을 25평 ----------
set_row('row-115', '<td class="price avg">23억 2,538</td>', '<td class="price avg">23억 1,893</td>')
set_row('row-115', '<td class="hh n">26건</td>', '<td class="hh n">28건</td>')
detail_sub1('row-115', '26건 / 930세대', '28건 / 930세대')

# ---------- row-117 올림픽훼밀리타운 31평: 최저가 동일(22억 8,000) 대표 1위 교체(2669681860 → 2669848790), 103B 14→15건 ----------
oa = old_anchors('row-117')
assert len(oa) == 3 and '2669681860' in oa[0], oa[0][:200]
set_top3('row-117', [
    anchor('610', '2669848790', 1, '22억 8,000', '102동 · 중/15층 · 남향',
           '조합설립 임박 · 빠른 재건축 · 초역세권 · 편의시설 근접 · 가성비 최고 · 갭투자 가능 (104A)',
           ['훼미리삼성공인중개사사무소', '중개사19곳', '확인 2026.12.23']),
    oa[1],
    oa[2],
])
set_row('row-117', '<td class="price avg">24억 9,303</td>', '<td class="price avg">24억 9,324</td>')
set_row('row-117', '<td class="hh n">33건</td>', '<td class="hh n">34건</td>')
detail_sub1('row-117', '33건 / 4,494세대', '34건 / 4,494세대')
detail_sub1('row-117', '103B(14건·최저 23억 5,000)', '103B(15건·최저 23억 5,000)')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
