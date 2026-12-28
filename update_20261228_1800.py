# -*- coding: utf-8 -*-
# 2026-12-28 18:00 점검 반영:
#  - 최저가 하락 3건:
#    ① 이매동신3단지 37평 20억 5,000 → 20억 (기존 2위 2669908785 청구공인중개사 사무소 호가 22억→20억 인하)
#    ② 이매삼성 32평 19억 5,000 → 19억 2,000 (기존 최저 2건 2668216945·2669831771 호가 인하)
#    ③ 이매동신9단지 37평 22억 8,000 → 22억 5,000 (신규 최저 매물 2670698677 진흥공인중개사사무소, 확인 26.12.28)
#  - 매물 수 668→671건(+3): 장미8단지현대 30평 13→14 · 신정8단지현대성우 25평 30→31 · 이매동신9단지 31평 10→11 ·
#    샘터마을 36평 10→11 · 푸른마을 25평 25→26 / 푸른마을 31평 10→9 · 올림픽훼밀리타운 31평 36→35
#  - 55개 행 단순평균 21억 1,963→21억 1,712(-25만)
#  - avg 갱신 11행: row-3·24·28·30·45·47·48·113·115·116·117
#  - TOP3 갱신 12행: row-3·8·18·24·45·48·57·58·114·115·116·117(104A)
#  - 실거래 58개 평형은 09:00 값 유지(재확인 안 함); gap 재계산은 최저가가 바뀐 row-3·45·48만
import json
import re

RAW = '/workspace/handoffs/🏢-18시-아파트-35개-단지-최저-매물-점검-16/data/raw.jsonl'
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
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:140])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:120])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_span(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.end(), h.index('</details>', m.end())


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:100])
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


def clean_rn(s):
    return re.sub(r'\s+', ' ', s.replace('()', '')).strip()


def metas(rn, rc, cf):
    ms = [clean_rn(rn)]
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


def set_top(rid, arts, suffix=''):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index('최저가 매물 TOP ')
    hdr_end = seg.index('</h4>', k)
    hdr = seg[k:hdr_end]
    after = seg[hdr_end:]
    a0 = after.index('<a class="deal deal-link"')
    last = None
    for mm in re.finditer(r'<a class="deal deal-link".*?</a>', after, re.S):
        last = mm
    assert last, rid
    anchors = [anchor(a, r, suffix) for r, a in enumerate(arts, 1)]
    new_seg = seg[:k] + hdr + after[:a0] + '\n                '.join(anchors) + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-28 15:00 KST', 'Last updated: 2026-12-28 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-28 12:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-28 15:00) 대비 최저가 하락 3건</span>')
sub1('<div class="v" id="k-avg">21억 1,963</div>', '<div class="v" id="k-avg">21억 1,712</div>')
sub1('<span class="chip">실매물 <b id="c-total">668</b>건</span>',
     '<span class="chip">실매물 <b id="c-total">671</b>건</span>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 668건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 671건</small></div>')

# ---------- chg-list: 최저가 하락 3건 ----------
chg_items = (
    '<li class="chg-item"><a class="nm" href="#row-3">이매삼성 32평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">19억 5,000 → <b>19억 2,000</b> · 1015동 9/15층 동향 106㎡ '
    '(제일공인중개사사무소·웰컴공인중개사사무소, 중개사 3곳·5곳, 확인 26.12.15·26.12.23; '
    '「32올수리확장샷시구청토지거래허가서작성비용무료」·「강추급매 협의가 2년전샷시포함특올수리 특별정비구역 전망」 — '
    '기존 최저 매물 2건(2668216945·2669831771)의 호가가 19억 5,000 → 19억 2,000으로 내려 최저가 하락. '
    '19억 2,000 동일가 2건, 3위 1025동 6/16층 남향 래미안공인중개사사무소 19억 5,000(2668764226)으로 밀림. '
    '매물 9건 유지, 평균 20억 4,222 → 20억 3,556, 실거래 19억 9,000 대비 -2.0% → -3.5%)</span>'
    '<span class="chg-diff down">-3,000만</span><span class="chg-time">12-28 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-45">이매동신3단지 37평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">20억 5,000 → <b>20억</b> · 302동 5/12층 동향 124.14㎡ '
    '(청구공인중개사 사무소, 확인 26.12.23; 「올수리깨끗,방4화2,산전망,초중고인접,인프라편리」 — '
    '기존 2위 매물 2669908785의 호가가 22억 → 20억으로 내려 최저가 하락. 20억 동일가 1건, '
    '직전 최저 302동 5/12층 남향 바른공인중개사사무소 20억 5,000(2670169870, 확인 26.12.24)은 2위로 밀림. '
    '매물 2건 유지, 평균 21억 2,500 → 20억 2,500, 실거래 20억 5,000 대비 0.0% → -2.4%)</span>'
    '<span class="chg-diff down">-5,000만</span><span class="chg-time">12-28 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-48">이매동신9단지 37평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">22억 8,000 → <b>22억 5,000</b> · 907동 16/18층 남향 124.18㎡ '
    '(진흥공인중개사사무소, 중개사 2곳, 확인 26.12.28 신규; 「38.특탄천뷰.주인특올수리.이매초.이매중.조정가」 — '
    '신규 최저 매물 2670698677 진입. 22억 5,000 동일가 1건, 직전 공동 최저 909동 13/18층 남향 2건'
    '(친절한공인중개사사무소 2669990053 · 홈피아공인중개사 사무소 2670626229, 22억 8,000)은 2·3위로 밀리고 '
    '23억 3,000(홈피아 2665390302)은 목록에서 사라짐. 매물 3건 유지, 평균 22억 9,667 → 22억 7,000, '
    '실거래 18억 2,000 대비 +25.3% → +23.6%)</span>'
    '<span class="chg-diff down">-3,000만</span><span class="chg-time">12-28 18:00 점검</span></li>\n'
)
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + chg_items)

# ---------- 최저가·평균·건수 변동 행 ----------
# row-3 이매삼성 32평: 최저 19억 5,000→19억 2,000, avg 20억 4,222→20억 3,556, gap -2.0%→-3.5%
set_row('row-3', '<td class="price min">19억 5,000 <span class="flr">9/15층</span></td>',
        '<td class="price min">19억 2,000 <span class="flr">9/15층</span></td>')
set_row('row-3', '<td class="price avg">20억 4,222</td>', '<td class="price avg">20억 3,556</td>')
set_row('row-3', '<td class="gap down">-2.0%</td>', '<td class="gap down">-3.5%</td>')
detail_sub1('row-3', '<span class="k">최저 호가 − 실거래</span><span class="v">-4,000 (-2.0%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-7,000 (-3.5%)</span>')

# row-45 이매동신3단지 37평: 최저 20억 5,000→20억, avg 21억 2,500→20억 2,500, gap 0.0%→-2.4%
set_row('row-45', '<td class="price min">20억 5,000 <span class="flr">5/12층</span></td>',
        '<td class="price min">20억 <span class="flr">5/12층</span></td>')
set_row('row-45', '<td class="price avg">21억 2,500</td>', '<td class="price avg">20억 2,500</td>')
set_row('row-45', '<td class="gap">0.0%</td>', '<td class="gap down">-2.4%</td>')

# row-48 이매동신9단지 37평: 최저 22억 8,000→22억 5,000(16/18층), avg 22억 9,667→22억 7,000, gap +25.3%→+23.6%
set_row('row-48', '<td class="price min">22억 8,000 <span class="flr">13/18층</span></td>',
        '<td class="price min">22억 5,000 <span class="flr">16/18층</span></td>')
set_row('row-48', '<td class="price avg">22억 9,667</td>', '<td class="price avg">22억 7,000</td>')
set_row('row-48', '<td class="gap up">+25.3%</td>', '<td class="gap up">+23.6%</td>')
detail_sub1('row-48', '최근 실거래가 2025.09(18억 2,000)라 호가(22억 8,000~23억 3,000)와 25% 차이 — 거래가 뜸한 평형.',
            '최근 실거래가 2025.09(18억 2,000)라 호가(22억 5,000~22억 8,000)와 24% 차이 — 거래가 뜸한 평형.')

# row-30 이매금강 30평: avg 20억 2,000→20억 1,545
set_row('row-30', '<td class="price avg">20억 2,000</td>', '<td class="price avg">20억 1,545</td>')

# row-24 장미8단지현대 30평: avg 16억 1,346→16억 1,107, 13→14건
set_row('row-24', '<td class="price avg">16억 1,346</td>', '<td class="price avg">16억 1,107</td>')
set_row('row-24', '<td class="hh n">13건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-24', '13건 / 2,136세대', '14건 / 2,136세대')

# row-28 신정8단지현대성우 25평: avg 12억 2,550→12억 2,597, 30→31건
set_row('row-28', '<td class="price avg">12억 2,550</td>', '<td class="price avg">12억 2,597</td>')
set_row('row-28', '<td class="hh n">30건</td>', '<td class="hh n">31건</td>')
detail_sub1('row-28', '30건 / 1,239세대', '31건 / 1,239세대')

# row-47 이매동신9단지 31평: avg 19억 5,100→19억 5,091, 10→11건
set_row('row-47', '<td class="price avg">19억 5,100</td>', '<td class="price avg">19억 5,091</td>')
set_row('row-47', '<td class="hh n">10건</td>', '<td class="hh n">11건</td>')
detail_sub1('row-47', '10건 / 116세대', '11건 / 116세대')

# row-113 샘터마을 36평: avg 27억 5,700→27억 7,455, 10→11건
set_row('row-113', '<td class="price avg">27억 5,700</td>', '<td class="price avg">27억 7,455</td>')
set_row('row-113', '<td class="hh n">10건</td>', '<td class="hh n">11건</td>')
detail_sub1('row-113', '10건 / 628세대', '11건 / 628세대')

# row-115 푸른마을 25평: avg 23억 2,320→23억 2,038, 25→26건
set_row('row-115', '<td class="price avg">23억 2,320</td>', '<td class="price avg">23억 2,038</td>')
set_row('row-115', '<td class="hh n">25건</td>', '<td class="hh n">26건</td>')
detail_sub1('row-115', '25건 / 930세대', '26건 / 930세대')

# row-116 푸른마을 31평: avg 24억 7,400→24억 6,000, 10→9건
set_row('row-116', '<td class="price avg">24억 7,400</td>', '<td class="price avg">24억 6,000</td>')
set_row('row-116', '<td class="hh n">10건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-116', '10건 / 930세대', '9건 / 930세대')

# row-117 올림픽훼밀리타운 31평: avg 24억 5,889→24억 6,000, 36→35건(104A 19→18)
set_row('row-117', '<td class="price avg">24억 5,889</td>', '<td class="price avg">24억 6,000</td>')
set_row('row-117', '<td class="hh n">36건</td>', '<td class="hh n">35건</td>')
detail_sub1('row-117', '36건 / 4,494세대', '35건 / 4,494세대')
detail_sub1('row-117', '104A(19건·최저 22억 3,000)', '104A(18건·최저 22억 3,000)')

# ---------- TOP3 갱신 12행 ----------
TOP = {
    'row-3': ['2668216945', '2669831771', '2668764226'],
    'row-8': ['2670618101', '2670720578', '2668984123'],
    'row-18': ['2667907795', '2669070268', '2669162042'],
    'row-24': ['2668026438', '2668317292', '2670727453'],
    'row-45': ['2669908785', '2670169870'],
    'row-48': ['2670698677', '2669990053', '2670626229'],
    'row-57': ['2670015679', '2670714260', '2670195830'],
    'row-58': ['2669755529', '2670727428', '2666646638'],
    'row-114': ['2669856605', '2669692174', '2669256429'],
    'row-115': ['2670711714', '2668156304', '2670210218'],
    'row-116': ['2669561007', '2670585451', '2670684673'],
    'row-117': ['2670720779', '2670725734', '2670710952'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len, 'top3 rows', len(TOP))
