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
sub1('Last updated: 2026-12-23 15:00 KST', 'Last updated: 2026-12-23 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-23 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-23 15:00) 대비 변동 없음</span>')
sub1('<b id="c-total">695</b>', '<b id="c-total">696</b>')
sub1('<div class="v" id="k-avg">21억 2,189</div>', '<div class="v" id="k-avg">21억 2,192</div>')
sub1('58<small>개 평형 · 695건</small>', '58<small>개 평형 · 696건</small>')

# ---------- row-104 강남데시앙포레 25평: 매물 수 20→21 (82B +1, 신규 24억 2669948442), 평균 22억 5,150→22억 5,857 ----------
set_row('row-104', '<td class="price avg">22억 5,150</td>', '<td class="price avg">22억 5,857</td>')
set_row('row-104', '<td class="hh n">20건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-104', '20건 / 787세대', '21건 / 787세대')

# ---------- row-112 가람 30평: 매물 수 13 유지, 평균 30억→29억 9,615 (4위 이하 1건 5,000만 인하 영향) ----------
set_row('row-112', '<td class="price avg">30억</td>', '<td class="price avg">29억 9,615</td>')

# ---------- row-117 올림픽훼밀리타운 31평: 평균 24억 9,324→24억 9,176 (104A 23억 신규 2669951563), TOP3 2·3위 교체 ----------
set_row('row-117', '<td class="price avg">24억 9,324</td>', '<td class="price avg">24억 9,176</td>')
oa = old_anchors('row-117')
assert len(oa) == 3 and '2669909531' in oa[0] and '2669568738' in oa[1] and '2669490073' in oa[2], [x[:120] for x in oa]
a3 = oa[1].replace('<div class="rank g">2</div>', '<div class="rank g">3</div>')
assert a3 != oa[1]
set_top3('row-117', [
    oa[0],
    anchor('610', '2669951563', 2, '23억', '106동 · 고/15층 · 남향',
           '32 · 빠른재건축 · 조합설립임박 · 초역세권 · 주거환경 좋은 로열동 (104A)',
           ['훼미리삼성공인중개사사무소', '중개사18곳', '확인 2026.12.23']),
    a3,
])

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
