import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-11/data/raw.jsonl'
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
    k = m.start()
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
sub1('Last updated: 2026-12-24 09:00 KST', 'Last updated: 2026-12-24 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-23 18:00) 대비 최저매물 빠짐(상승) 1건</span>',
     '<span class="chg-badge">직전 점검(12-24 09:00) 대비 최저가 하락 1건</span>')
sub1('<b id="c-total">685</b>', '<b id="c-total">694</b>')
sub1('<div class="v" id="k-avg">21억 2,330</div>', '<div class="v" id="k-avg">21억 2,255</div>')
sub1('58<small>개 평형 · 685건</small>', '58<small>개 평형 · 694건</small>')

chg_new = (
    '<li class="chg-item"><a class="nm" href="#row-103">수서한아름 36평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">26억 7,000 → <b>26억</b> · 103동 3/11층 남향 120㎡ (제일공인중개사사무소, 확인 26.12.24 신규; '
    '「수서역세권 재건축 추진중, 투자가치최고, 교통요지」. 26억 동일가 3건 — 103동 3/11층 남향 제일공인중개사사무소 2670014293 · '
    '103동 저/11층 남향 제일공인중개사사무소 2670059625 · 103동 3/11층 남향 남서울부동산중개법인주식회사 2670085625(중개사 4곳). '
    '직전 최저 104동 중/11층 남향 현대제일공인중개사사무소 26억 7,000은 4위로 밀림, 매물 18→20건)</span>'
    '<span class="chg-diff down">-7,000만</span><span class="chg-time">12-24 12:00 점검</span></li>\n'
)
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + chg_new)

# ---------- 최저가·평균·건수 변동 행 ----------
# row-2 이매삼성 27평: 평균 17억 9,000 → 17억 7,714, 6→7건
set_row('row-2', '<td class="price avg">17억 9,000</td>', '<td class="price avg">17억 7,714</td>')
set_row('row-2', '<td class="hh n">6건</td>', '<td class="hh n">7건</td>')
detail_sub1('row-2', '6건 / 1,162세대', '7건 / 1,162세대')

# row-17 이매한신 25평: 평균 18억 526 → 18억 263
set_row('row-17', '<td class="price avg">18억 526</td>', '<td class="price avg">18억 263</td>')

# row-18 이매한신 32평: 평균 20억 1,500 → 20억 1,600, 14→15건
set_row('row-18', '<td class="price avg">20억 1,500</td>', '<td class="price avg">20억 1,600</td>')
set_row('row-18', '<td class="hh n">14건</td>', '<td class="hh n">15건</td>')
detail_sub1('row-18', '14건 / 1,184세대', '15건 / 1,184세대')

# row-101 삼익 26평: 평균 23억 8,741 → 23억 8,857, 27→28건
set_row('row-101', '<td class="price avg">23억 8,741</td>', '<td class="price avg">23억 8,857</td>')
set_row('row-101', '<td class="hh n">27건</td>', '<td class="hh n">28건</td>')
detail_sub1('row-101', '27건 / 645세대', '28건 / 645세대')

# row-102 삼익 34평: 평균 31억 6,000 → 31억 4,000
set_row('row-102', '<td class="price avg">31억 6,000</td>', '<td class="price avg">31억 4,000</td>')

# row-103 수서한아름 36평: 최저 26억 7,000 → 26억, 평균 28억 833 → 27억 9,300, gap +11.3% → +8.3%, 18→20건
set_row('row-103', '<td class="price min">26억 7,000 <span class="flr">저/12층</span></td>',
        '<td class="price min">26억 <span class="flr">3/11층</span></td>')
set_row('row-103', '<td class="price avg">28억 833</td>', '<td class="price avg">27억 9,300</td>')
set_row('row-103', '<td class="gap up">+11.3%</td>', '<td class="gap up">+8.3%</td>')
set_row('row-103', '<td class="hh n">18건</td>', '<td class="hh n">20건</td>')
detail_sub1('row-103', '18건 / 498세대', '20건 / 498세대')
detail_sub1('row-103', '<span class="k">최저 호가 − 실거래</span><span class="v">+11.3%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">+8.3%</span>')

# row-105 강남데시앙포레 34평: 평균 24억 4,000 → 24억 5,500, 3→4건
set_row('row-105', '<td class="price avg">24억 4,000</td>', '<td class="price avg">24억 5,500</td>')
set_row('row-105', '<td class="hh n">3건</td>', '<td class="hh n">4건</td>')
detail_sub1('row-105', '3건 / 787세대', '4건 / 787세대')

# row-108 한솔마을 33평: 평균 27억 6,833 → 27억 6,960, 24→25건
set_row('row-108', '<td class="price avg">27억 6,833</td>', '<td class="price avg">27억 6,960</td>')
set_row('row-108', '<td class="hh n">24건</td>', '<td class="hh n">25건</td>')
detail_sub1('row-108', '24건 / 570세대', '25건 / 570세대')

# row-109 상록수 27평: 평균 26억 1,821 → 26억 1,200, 28→30건
set_row('row-109', '<td class="price avg">26억 1,821</td>', '<td class="price avg">26억 1,200</td>')
set_row('row-109', '<td class="hh n">28건</td>', '<td class="hh n">30건</td>')
detail_sub1('row-109', '28건 / 740세대', '30건 / 740세대')

# row-117 올림픽훼밀리타운 31평: 평균 24억 8,546 → 24억 8,303
set_row('row-117', '<td class="price avg">24억 8,546</td>', '<td class="price avg">24억 8,303</td>')

# ---------- TOP3 갱신 ----------
TOP = {
    'row-2': ['2670002725', '2670064586', '2669823935'],
    'row-8': ['2666071410', '2670027075', '2668776160'],
    'row-10': ['2669157355', '2669666627', '2669730292'],
    'row-17': ['2667849418', '2668932438', '2669200710'],
    'row-18': ['2663753040', '2663891210', '2667907795'],
    'row-21': ['2668502491', '2669577979', '2664813797'],
    'row-26': ['2669123179', '2665707733', '2666825470'],
    'row-27': ['2668203218', '2669376203', '2668749478'],
    'row-28': ['2668352502', '2666835940', '2669676103'],
    'row-33': ['2668465985', '2670098034', '2667491140'],
    'row-37': ['2666944068', '2669915843', '2670072550'],
    'row-38': ['2666782653', '2669952959', '2667722060'],
    'row-39': ['2665222584', '2668881956', '2669626700'],
    'row-41': ['2665875389', '2668425584', '2668994695'],
    'row-42': ['2666897791', '2667099808', '2668210421'],
    'row-44': ['2666433679', '2669567328', '2669909389'],
    'row-47': ['2669803638', '2669966928', '2668385800'],
    'row-48': ['2669990053', '2665390302'],
    'row-51': ['2665223637', '2665368369', '2668371476'],
    'row-52': ['2668476451', '2666685506', '2669581716'],
    'row-56': ['2667345161', '2667824560', '2668136601'],
    'row-57': ['2669363181', '2670015679', '2664869910'],
    'row-58': ['2669755529', '2670024221', '2666646638'],
    'row-101': ['2667292922', '2667334544', '2668521489'],
    'row-102': ['2668017496', '2669004402', '2668487032'],
    'row-103': ['2670014293', '2670059625', '2670085625'],
    'row-105': ['2665249269', '2664128693', '2669566720'],
    'row-106': ['2667296552', '2669283156', '2669395438'],
    'row-107': ['2669472346', '2667503553', '2668752977'],
    'row-108': ['2670051838', '2665974737', '2665043083'],
    'row-116': ['2669561007', '2669899051', '2670067712'],
    'row-117': ['2670039365', '2670081838', '2669568738'],
}

for rid, arts in TOP.items():
    anchors = []
    for k, a in enumerate(arts, 1):
        suffix = ' (104A)' if rid == 'row-117' else ''
        anchors.append(anchor(a, k, suffix))
    set_top(rid, anchors)

open(p, 'w', encoding='utf-8').write(h)
print('updated rows top3:', len(TOP))
