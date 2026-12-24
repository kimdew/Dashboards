import json
import re

RAW = '/workspace/handoffs/🏢-18시-아파트-35개-단지-최저-매물-점검-12/data/raw.jsonl'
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
# 변동 없음(최저가 하락/신규/빠짐 0건): 시각·배지만 갱신, chg-list 추가 없음
sub1('Last updated: 2026-12-24 15:00 KST', 'Last updated: 2026-12-24 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-24 12:00) 대비 최저가 하락 3건</span>',
     '<span class="chg-badge">직전 점검(12-24 15:00) 대비 변동 없음</span>')
sub1('<b id="c-total">696</b>', '<b id="c-total">701</b>')
sub1('<div class="v" id="k-avg">21억 2,156</div>', '<div class="v" id="k-avg">21억 2,136</div>')
sub1('58<small>개 평형 · 696건</small>', '58<small>개 평형 · 701건</small>')

# ---------- 평균·건수 변동 행 ----------
# row-13 신정1단지주공 25평: 평균 13억 941 → 13억 1,263, 17→19건
set_row('row-13', '<td class="price avg">13억 941</td>', '<td class="price avg">13억 1,263</td>')
set_row('row-13', '<td class="hh n">17건</td>', '<td class="hh n">19건</td>')
detail_sub1('row-13', '<span class="v">17건 / 1,044세대</span>', '<span class="v">19건 / 1,044세대</span>')

# row-28 신정8단지현대성우 25평: 평균 12억 2,328 → 12억 2,383, 29→30건
set_row('row-28', '<td class="price avg">12억 2,328</td>', '<td class="price avg">12억 2,383</td>')
set_row('row-28', '<td class="hh n">29건</td>', '<td class="hh n">30건</td>')
detail_sub1('row-28', '<span class="v">29건 / 1,239세대</span>', '<span class="v">30건 / 1,239세대</span>')

# row-57 탑경남 27평: 평균 15억 2,833 → 15억 2,000, 6→7건
set_row('row-57', '<td class="price avg">15억 2,833</td>', '<td class="price avg">15억 2,000</td>')
set_row('row-57', '<td class="hh n">6건</td>', '<td class="hh n">7건</td>')

# row-117 올림픽훼밀리타운 31평: 평균 24억 7,118 → 24억 6,486, 34→35건
set_row('row-117', '<td class="price avg">24억 7,118</td>', '<td class="price avg">24억 6,486</td>')
set_row('row-117', '<td class="hh n">34건</td>', '<td class="hh n">35건</td>')
detail_sub1('row-117', '<span class="v">34건 / 4,494세대</span>', '<span class="v">35건 / 4,494세대</span>')
detail_sub1('row-117', '103B(15건·최저 23억 5,000)와 104A(19건·최저 22억 3,000)를 합산',
            '103B(16건·최저 23억)와 104A(19건·최저 22억 3,000)를 합산')

# ---------- TOP3 갱신 ----------
TOP = {
    'row-10': (['2669666627', '2670030391', '2670219116'], None),
    'row-11': (['2670226978', '2664019917', '2669430925'], None),
    'row-47': (['2669803638', '2670196713', '2668385800'], None),
    'row-57': (['2670015679', '2670223912', '2670195830'], None),
    'row-58': (['2669755529', '2666730607', '2666646638'], None),
    'row-115': (['2668953109', '2668156304', '2670137230'], None),
    'row-117': (['2670216960', '2670225220', '2670157756'], None),
}

for rid, (arts, nn) in TOP.items():
    anchors = []
    for k, a in enumerate(arts, 1):
        suffix = ' (104A)' if rid == 'row-117' else ''
        anchors.append(anchor(a, k, suffix))
    set_top(rid, anchors, nn)

open(p, 'w', encoding='utf-8').write(h)
print('updated rows top3:', len(TOP))
