# -*- coding: utf-8 -*-
# 2026-12-29 12:00 점검 반영:
#  - 최저가 변동 0건(하락 0 · 신규 최저가 0 · 최저매물 빠짐 0) — 55개 행 최저가 모두 직전(12-29 09:00)과 동일
#    (이매동신3단지 37평 20억 청구공인 302동 5/12층 동향 유지 확인)
#  - 매물 수 666→675건(+9): 이매한신 32평 12→13 · 아름4단지두산삼호 37평 3→4 · 신정8단지현대성우 25평 31→32 ·
#    신정1단지주공 25평 17→19 · 이매동신9단지 31평 11→12 · 아름7단지효성 36평 7→8 · 이매성지 31평 21→22 ·
#    목련타운 36평 6→7 (증가만)
#  - 55개 행 단순평균 21억 1,685→21억 1,682(-3만)
#  - 평균·건수 변동 10행: row-18·21·28·13·15·41·47·53·49·114
#  - TOP3 갱신 19행: row-2·3·5·8·17·18·21·33·37·39·44·52·57·58·105·106·114·116·117(104A)
#  - TOP3 앵커 중개사 수(회전수) 변동 6행(목록 동일): row-7 2668257909 2→1곳 · row-20 2670134592 8→7곳 ·
#    row-30 2669494768 5→3곳 · row-41 2668425584 3→2곳 · row-49 2668879497 4→2곳 · row-103 2670085625 4→5곳
#  - 최저 층 배지: row-105 대표매물 교체(2665249269 저/12 → 2670818542 중/12) 저/12→중/12 ·
#    이전부터 어긋나 있던 row-57(3/16→2/16, 2670015679 2/16) · row-7(14/14층(탑층)→1/13층, 2667451355 1/13) 정정
#  - 실거래: 09:00 값 유지(하루 1회 09:00 확인 원칙) — gap 변동 없음, KPI 변동 없음
#  - row-23 장미8단지현대 27평(90·91㎡ 합산) TOP3는 기존 90㎡ 목록 유지 규칙대로 변경하지 않음
import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-16/data/raw.jsonl'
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
    return re.sub(r'\s*\(\)\s*', '', s).strip()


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
sub1('Last updated: 2026-12-29 09:00 KST', 'Last updated: 2026-12-29 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-28 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-29 09:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,685</div>', '<div class="v" id="k-avg">21억 1,682</div>')
sub1('<b id="c-total">666</b>', '<b id="c-total">675</b>')
sub1('58<small>개 평형 · 666건</small>', '58<small>개 평형 · 675건</small>')

# ---------- 평균·건수 변동 10행 ----------
AC = [
    ('row-18', '20억 2,000', '20억 1,077', 12, 13, '1,184'),
    ('row-21', '19억 9,333', '19억 9,250', 3, 4, '1,132'),
    ('row-28', '12억 2,597', '12억 2,641', 31, 32, '1,239'),
    ('row-13', '13억 1,353', '13억 1,474', 17, 19, '1,044'),
    ('row-15', '15억 3,929', '15억 3,357', None, None, None),
    ('row-41', '19억 9,929', '19억 9,857', None, None, None),
    ('row-47', '19억 5,091', '19억 5,083', 11, 12, '116'),
    ('row-53', '25억 4,286', '25억 5,000', 7, 8, '388'),
    ('row-49', '20억 6,333', '20억 6,409', 21, 22, '168'),
    ('row-114', '29억 6,167', '29억 6,714', 6, 7, '650'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                    '">%d건 / %s세대</span>' % (nn, sed))

# ---------- 최저 층 배지 ----------
# row-105 강남데시앙포레 34평: 대표매물 교체(2665249269 저/12 → 2670818542 중/12)
set_row('row-105', '<td class="price min">24억 <span class="flr">저/12층</span></td>',
        '<td class="price min">24억 <span class="flr">중/12층</span></td>')
# row-57 탑경남 27평: 3/16→2/16 (2670015679 704동 2/16층 동향)
set_row('row-57', '<td class="price min">14억 5,000 <span class="flr">3/16층</span></td>',
        '<td class="price min">14억 5,000 <span class="flr">2/16층</span></td>')
# row-7 장미1단지동부 26평: 14/14층(탑층)→1/13층 (2667451355 139동 1/13층 남향)
set_row('row-7', '<td class="price min">15억 <span class="flr warn-flr">14/14층(탑층)</span></td>',
        '<td class="price min">15억 <span class="flr warn-flr">1/13층</span></td>')

# ---------- TOP3 갱신 19행 ----------
TOP = {
    'row-2': ['2670655333', '2670792090', '2670405903'],
    'row-3': ['2670793934', '2670811246', '2668764226'],
    'row-5': ['2670812606', '2669317128', '2669035068'],
    'row-8': ['2670618101', '2670720578', '2670108164'],
    'row-17': ['2670176333', '2670801247', '2667849418'],
    'row-18': ['2667907795', '2670742285', '2669070268'],
    'row-21': ['2668502491', '2669577979', '2670840901'],
    'row-33': ['2668465985', '2670231237', '2670786613'],
    'row-37': ['2669915843', '2670161311', '2670818819'],
    'row-39': ['2668881956', '2670800937', '2670831705'],
    'row-44': ['2666433679', '2669567328', '2670848484'],
    'row-52': ['2670795607', '2666685506', '2669581716'],
    'row-57': ['2670015679', '2670853501', '2670195830'],
    'row-58': ['2669755529', '2670788860', '2666646638'],
    'row-105': ['2670818542', '2670821006', '2669566720'],
    'row-106': ['2670816416', '2670831461', '2669395438'],
    'row-114': ['2669856605', '2669692174', '2670720630'],
    'row-116': ['2669561007', '2670684673', '2670726766'],
    'row-117': ['2670843691', '2670840726', '2670812699'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 6행 ----------
RC = [
    ('row-7', '2668257909', '<span>중개사2곳</span>', ''),
    ('row-20', '2670134592', '<span>중개사8곳</span>', '<span>중개사7곳</span>'),
    ('row-30', '2669494768', '<span>중개사5곳</span>', '<span>중개사3곳</span>'),
    ('row-41', '2668425584', '<span>중개사3곳</span>', '<span>중개사2곳</span>'),
    ('row-49', '2668879497', '<span>중개사4곳</span>', '<span>중개사2곳</span>'),
    ('row-103', '2670085625', '<span>중개사4곳</span>', '<span>중개사5곳</span>'),
]
for rid, art, old, new in RC:
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index(art)
    e = seg.index('</a>', k)
    sub = seg[k:e]
    assert sub.count(old) == 1, (rid, art, old)
    seg = seg[:k] + sub.replace(old, new, 1) + seg[e:]
    h = h[:i] + seg + h[j:]

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
