# -*- coding: utf-8 -*-
# 2026-12-30 15:00 점검 반영:
#  - 최저가 변동 0 (하락/신규/빠짐 모두 0) → #chg-box 배지만 '직전 점검(12-30 12:00) 대비 변동 없음'
#  - 매물 수 687→691건(+4): 신정8단지현대성우 25평 32→33 · 신정1단지주공 25평 20→21 · 이매성지 31평 20→21 · 샘터마을 36평 13→14
#  - 55개 행 단순평균 21억 1,589→21억 1,554(-35만)
#  - 평균·건수 변동 6행: row-28 · row-13 · row-44 · row-49 · row-58 · row-113
#  - TOP3 목록 갱신 12행: row-5 · row-11 · row-17 · row-31 · row-35 · row-41 · row-44 · row-51 · row-53 · row-102 · row-114 · row-117(104A)
#  - TOP3 앵커 중개사 수 변동 1행(목록 동일): row-116 2위 2670684673 21→24곳 (row-117 1위 14→15곳은 set_top 포함)
#  - 최저 층 배지 변동 없음
#  - 실거래: 09:00 값 유지(하루 1회 09:00 확인 원칙), gap 변동 없음
#  - row-23 장미8단지현대 27평(90·91㎡ 합산) TOP3는 기존 90㎡ 목록 유지 규칙대로 변경하지 않음
import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-18/data/raw.jsonl'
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
sub1('Last updated: 2026-12-30 12:00 KST', 'Last updated: 2026-12-30 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-30 09:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-30 12:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,589</div>', '<div class="v" id="k-avg">21억 1,554</div>')
sub1('<b id="c-total">687</b>', '<b id="c-total">691</b>')
sub1('58<small>개 평형 · 687건</small>', '58<small>개 평형 · 691건</small>')

# ---------- 평균·건수 변동 6행 ----------
AC = [
    ('row-28', '12억 2,500', '12억 2,273', 32, 33, '1,239'),
    ('row-13', '13억 1,800', '13억 1,762', 20, 21, '1,044'),
    ('row-44', '20억 2,333', '20억 1,333', None, None, None),
    ('row-49', '20억 6,900', '20억 6,571', 20, 21, '168'),
    ('row-58', '17억 4,600', '17억 3,600', None, None, None),
    ('row-113', '27억 6,077', '27억 6,714', 13, 14, '628'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                    '">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 갱신 12행 ----------
TOP = {
    'row-5': ['2671079898', '2671054600', '2669035068'],
    'row-11': ['2671014020', '2671108367', '2670227067'],
    'row-17': ['2670176333', '2671082909', '2667849418'],
    'row-31': ['2671080473', '2665192720', '2670932111'],
    'row-35': ['2669611601', '2670520633', '2671101652'],
    'row-41': ['2668425584', '2669003549', '2669946986'],
    'row-44': ['2666433679', '2669567328', '2671099497'],
    'row-51': ['2665223637', '2668371476', '2671088021'],
    'row-53': ['2671108855', '2666021929', '2668041492'],
    'row-102': ['2669004402', '2671079808', '2668487032'],
    'row-114': ['2669856605', '2671091216', '2670720630'],
    'row-117': ['2671043228', '2671089495', '2671103681'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 1행 ----------
RC = [
    ('row-116', '2670684673', '<span>중개사21곳</span>', '<span>중개사24곳</span>'),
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
