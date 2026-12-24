import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-12/data/raw.jsonl'
raw = {}
for line in open(RAW, encoding='utf-8'):
    if line.strip():
        o = json.loads(line)
        raw[o['c']] = o

ART = {}
for c, o in raw.items():
    for a, v in o['ar'].items():
        if isinstance(v, dict) and v.get('top'):
            for t in v['top']:
                ART[t[4]] = (c, t)

p = 'index.html'
h = open(p, encoding='utf-8').read()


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


def pk(v):
    eok, man = divmod(v, 10000)
    return ('%d억' % eok) if man == 0 else ('%d억 %s' % (eok, format(man, ',')))


def feats(s):
    return re.sub(r'\s+', ' ', s.replace(',', ' · ')).strip()


def metas(rn, rc, cf):
    ms = [rn]
    if rc > 1:
        ms.append('중개사%d곳' % rc)
    ms.append('확인 %s.%s.%s' % (cf[:4], cf[4:6], cf[6:8]))
    return ''.join('<span>' + m + '</span>' for m in ms)


def anchor(art, rank, suffix=''):
    c, t = ART[art]
    price, fl, dr, bn, no, rn, rc, cf, ft = t
    rk = '' if rank == 1 else ' g'
    loc = '%s · %s층 · %s' % (bn, fl, dr)
    return ANCHOR_TPL.format(c=c, art=no, rk=rk, rank=rank, price=pk(price), loc=loc,
                             feat=feats(ft) + suffix, meta=metas(rn, rc, cf))


def set_top(rid, anchors, new_n=None):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    m = re.search(r'최저가 매물 TOP (\d+)</h4>', seg)
    assert m, rid
    if new_n is not None and int(m.group(1)) != new_n:
        seg = seg[:m.start()] + '최저가 매물 TOP %d</h4>' % new_n + seg[m.end():]
    k = seg.index('최저가 매물 TOP ')
    after = seg[k:]
    a0 = after.index('<a class="deal deal-link"')
    last = None
    for mm in re.finditer(r'<a class="deal deal-link".*?</a>', after, re.S):
        last = mm
    assert last, rid
    new_block = '\n                '.join(anchors)
    new_seg = seg[:k] + after[:a0] + new_block + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-24 12:00 KST', 'Last updated: 2026-12-24 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-24 09:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-24 12:00) 대비 최저가 하락 3건</span>')
sub1('<b id="c-total">694</b>', '<b id="c-total">696</b>')
sub1('<div class="v" id="k-avg">21억 2,255</div>', '<div class="v" id="k-avg">21억 2,156</div>')
sub1('58<small>개 평형 · 694건</small>', '58<small>개 평형 · 696건</small>')

chg_items = [
    ('<li class="chg-item"><a class="nm" href="#row-17">이매한신 25평</a><span class="chg-tag down">최저가 하락</span>'
     '<span class="chg-val">17억 8,000 → <b>17억 5,000</b> · 207동 11/12층 남동향 84㎡ (명성공인중개사사무소, 확인 26.12.24 신규; '
     '「26샷시포함주인특올수리정상입주서현역,광역버스,셔틀버스편」, 중개사 1곳. 17억 5,000 동일가 1건. '
     '직전 최저 211동 3/25층 남동향 금탑공인중개사사무소 17억 8,000(중개사 5곳)은 2위로 밀림, 매물 19건 유지)</span>'
     '<span class="chg-diff down">-3,000만</span><span class="chg-time">12-24 15:00 점검</span></li>\n'),
    ('<li class="chg-item"><a class="nm" href="#row-45">이매동신3단지 37평</a><span class="chg-tag down">최저가 하락</span>'
     '<span class="chg-val">22억 → <b>21억</b> · 302동 5/12층 남향 124.14㎡ (바른공인중개사사무소, 확인 26.12.24 신규; '
     '「정상입주 가능하고, 반전세끼고 매수도 가능」, 중개사 1곳. 21억 동일가 1건. '
     '직전 최저 302동 5/12층 동향 청구공인중개사 사무소 22억(2669908785)은 2위, 매물 1→2건)</span>'
     '<span class="chg-diff down">-1억</span><span class="chg-time">12-24 15:00 점검</span></li>\n'),
    ('<li class="chg-item"><a class="nm" href="#row-117">올림픽훼밀리타운 31평</a><span class="chg-tag down">최저가 하락</span>'
     '<span class="chg-val">22억 8,000 → <b>22억 3,000</b> · 109동 저/15층 남향 104A㎡ (현대공인중개사사무소, 중개사 2곳, 확인 26.12.24 신규; '
     '「확장올수리,정원사용가,조합설립추진중」). 22억 3,000 동일가 1건. 104A 신규 228,000(102동 중/15층 남향, 삼진부동산중개법인주식회사 19곳)·'
     '230,000(106동 고/15층 남향, 삼진부동산중개법인주식회사 19곳)이 2·3위로 진입, 직전 1·2위(22억 8,000 훼미리단지내탑·23억 송파부동산중개법인)는 목록에서 사라짐. '
     '매물 33→34건, 103B 15건·104A 19건)</span>'
     '<span class="chg-diff down">-5,000만</span><span class="chg-time">12-24 15:00 점검</span></li>\n'),
]
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + ''.join(chg_items))

# ---------- 최저가·평균·건수 변동 행 ----------
# row-13 신정1단지주공 25평: 평균 13억 1,118 → 13억 941 (n 17 유지)
set_row('row-13', '<td class="price avg">13억 1,118</td>', '<td class="price avg">13억 941</td>')

# row-17 이매한신 25평: 최저 17억 8,000 → 17억 5,000, 평균 18억 263 → 17억 9,947, gap 0.0% → -1.7%
set_row('row-17', '<td class="price min">17억 8,000 <span class="flr">3/25층</span></td>',
        '<td class="price min">17억 5,000 <span class="flr">11/12층</span></td>')
set_row('row-17', '<td class="price avg">18억 263</td>', '<td class="price avg">17억 9,947</td>')
set_row('row-17', '<td class="gap">0.0%</td>', '<td class="gap down">-1.7%</td>')

# row-45 이매동신3단지 37평: 최저 22억 → 21억, 평균 22억 → 21억 5,000, gap +7.3% → +2.4%, 1→2건
set_row('row-45', '<td class="price min">22억 <span class="flr">5/12층</span></td>',
        '<td class="price min">21억 <span class="flr">5/12층</span></td>')
set_row('row-45', '<td class="price avg">22억</td>', '<td class="price avg">21억 5,000</td>')
set_row('row-45', '<td class="gap up">+7.3%</td>', '<td class="gap up">+2.4%</td>')
set_row('row-45', '<td class="hh n">1건</td>', '<td class="hh n">2건</td>')
detail_sub1('row-45', '1건 / 460세대', '2건 / 460세대')

# row-105 강남데시앙포레 34평: 평균 24억 5,500 → 24억 6,667, 4→3건
set_row('row-105', '<td class="price avg">24억 5,500</td>', '<td class="price avg">24억 6,667</td>')
set_row('row-105', '<td class="hh n">4건</td>', '<td class="hh n">3건</td>')
detail_sub1('row-105', '4건 / 787세대', '3건 / 787세대')

# row-112 가람 30평: 평균 29억 9,615 → 29억 9,643, 13→14건
set_row('row-112', '<td class="price avg">29억 9,615</td>', '<td class="price avg">29억 9,643</td>')
set_row('row-112', '<td class="hh n">13건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-112', '13건 / 496세대', '14건 / 496세대')

# row-117 올림픽훼밀리타운 31평: 최저 22억 8,000 → 22억 3,000, 평균 24억 8,303 → 24억 7,118, gap -8.8% → -10.8%, 33→34건
set_row('row-117', '<td class="price min">22억 8,000 <span class="flr">중/15층</span></td>',
        '<td class="price min">22억 3,000 <span class="flr">저/15층</span></td>')
set_row('row-117', '<td class="price avg">24억 8,303</td>', '<td class="price avg">24억 7,118</td>')
set_row('row-117', '<td class="gap down">-8.8%</td>', '<td class="gap down">-10.8%</td>')
set_row('row-117', '<td class="hh n">33건</td>', '<td class="hh n">34건</td>')
detail_sub1('row-117', '33건 / 4,494세대', '34건 / 4,494세대')
detail_sub1('row-117', '<span class="k">최저 호가 − 실거래</span><span class="v">-8.8%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-10.8%</span>')
detail_sub1('row-117', '103B(15건·최저 23억 5,000)와 104A(18건·최저 22억 8,000)를 합산',
            '103B(15건·최저 23억 5,000)와 104A(19건·최저 22억 3,000)를 합산')

# ---------- TOP3 갱신 ----------
TOP = {
    'row-8': (['2666071410', '2670027075', '2668984123'], None),
    'row-10': (['2669157355', '2669666627', '2670030391'], None),
    'row-17': (['2670176333', '2667849418', '2668932438'], None),
    'row-20': (['2665927414', '2670134592', '2668276764'], None),
    'row-27': (['2668203218', '2669376203', '2668902341'], None),
    'row-37': (['2666944068', '2669915843', '2670161311'], None),
    'row-41': (['2665875389', '2668425584', '2669003549'], None),
    'row-45': (['2670169870', '2669908785'], 2),
    'row-105': (['2665249269', '2669566720', '2670008339'], None),
    'row-115': (['2668953109', '2668156304', '2669175225'], None),
    'row-117': (['2670185065', '2670155268', '2670157756'], None),
}

for rid, (arts, nn) in TOP.items():
    anchors = []
    for k, a in enumerate(arts, 1):
        suffix = ' (104A)' if rid == 'row-117' else ''
        anchors.append(anchor(a, k, suffix))
    set_top(rid, anchors, nn)

open(p, 'w', encoding='utf-8').write(h)
print('updated rows top3:', len(TOP))
