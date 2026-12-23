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
sub1('Last updated: 2026-12-23 12:00 KST', 'Last updated: 2026-12-23 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-23 09:00) 대비 최저가 하락 2건</span>',
     '<span class="chg-badge">직전 점검(12-23 12:00) 대비 변동 없음</span>')
sub1('<b id="c-total">694</b>', '<b id="c-total">695</b>')
sub1('<div class="v" id="k-avg">21억 2,205</div>', '<div class="v" id="k-avg">21억 2,189</div>')
sub1('58<small>개 평형 · 694건</small>', '58<small>개 평형 · 695건</small>')

# ---------- row-3 이매삼성 32평: 최저가 동일(19억 5,000) · 평균 20억 4,500→20억 4,000 · 19억 5,000 대표/TOP3 갱신 ----------
set_row('row-3', '<td class="price avg">20억 4,500</td>', '<td class="price avg">20억 4,000</td>')
set_top3('row-3', [
    anchor('2493', '2664436996', 1, '19억 5,000', '1015동 · 15/15층 · 동향',
           '확장 올수리 · 정상입주 · 전망 굳 · 이매중 · 이매역 가까운 동',
           ['삼환공인중개사사무소', '확인 2026.11.27']),
    anchor('2493', '2668216945', 2, '19억 5,000', '1015동 · 9/15층 · 동향',
           '32 · 올수리 확장 · 샷시 · 구청 토지거래허가서 작성비용 무료',
           ['제일공인중개사사무소', '중개사3곳', '확인 2026.12.15']),
    anchor('2493', '2668764226', 3, '19억 5,000', '1025동 · 6/16층 · 남향',
           '7억 세안고 · 남향 · 이매역 가까워요',
           ['래미안공인중개사사무소', '중개사2곳', '확인 2026.12.17']),
])

# ---------- 평균·건수 변동 행 ----------
set_row('row-11', '<td class="price avg">16억 8,000</td>', '<td class="price avg">16억 7,889</td>')

set_row('row-24', '<td class="price avg">16억 1,700</td>', '<td class="price avg">16억 1,594</td>')
set_row('row-24', '<td class="hh n">15건</td>', '<td class="hh n">16건</td>')
detail_sub1('row-24', '15건 / 2,136세대', '16건 / 2,136세대')

set_row('row-37', '<td class="price avg">20억 2,750</td>', '<td class="price avg">20억 2,267</td>')
set_row('row-37', '<td class="hh n">16건</td>', '<td class="hh n">15건</td>')
detail_sub1('row-37', '16건 / 828세대', '15건 / 828세대')

set_row('row-41', '<td class="price avg">19억 9,933</td>', '<td class="price avg">20억 250</td>')
set_row('row-41', '<td class="hh n">15건</td>', '<td class="hh n">16건</td>')
detail_sub1('row-41', '15건 / 876세대', '16건 / 876세대')

# ---------- row-109 상록수 27평: 최저가 동일(24억 9,000) · 1위 대표 매물 교체(2668260119 → 2669894241) ----------
oa = old_anchors('row-109')
assert len(oa) == 3 and '2668260119' in oa[0], oa[0][:200]
set_top3('row-109', [
    anchor('868', '2669894241', 1, '24억 9,000', '102동 · 중/5층 · 남향',
           '재건축단지 · 최고의 투자 선택 · 정상거래 가능',
           ['롯데공인중개사사무소', '확인 2026.12.23']),
    oa[1],
    oa[2],
])

# ---------- row-49 이매성지 31평: 최저가 동일(19억 5,000) · 1위 대표 매물 교체(2664378517 → 2664339931) ----------
oa = old_anchors('row-49')
assert len(oa) == 3 and '2664378517' in oa[0], oa[0][:200]
set_top3('row-49', [
    anchor('2530', '2664339931', 1, '19억 5,000', '704동 · 1/12층 · 남향',
           '최근 샷시 교체 · 전체 올수리',
           ['신한공인중개사사무소', '중개사2곳', '확인 2026.11.27']),
    anchor('2530', '2664378517', 2, '19억 5,000', '703동 · 4/12층 · 남향',
           '급매 · 최근샷시포함 전체특올수리 · 초품아 · 정상입주',
           ['두산공인중개사사무소', '확인 2026.11.27']),
    anchor('2530', '2665183963', 3, '19억 5,000', '703동 · 4/12층 · 남향',
           '급매 · 최근 샷시포함 주인 전체 특올수리 · 정상',
           ['한양공인중개사사무소', '확인 2026.12.01']),
])

# ---------- row-117 올림픽훼밀리타운 31평: 최저가 동일(22억 8,000) · 1위 대표 매물 교체(2669848790 → 2669909531) ----------
oa = old_anchors('row-117')
assert len(oa) == 3 and '2669848790' in oa[0], oa[0][:200]
set_top3('row-117', [
    anchor('610', '2669909531', 1, '22억 8,000', '102동 · 중/15층 · 남향',
           '32A · 세안 · 주인근저당 협의가능 · 수서역세권 개발 · 재건축 진행중 (104A)',
           ['삼진부동산중개법인주식회사', '중개사19곳', '확인 2026.12.23']),
    oa[1],
    oa[2],
])

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
