# -*- coding: utf-8 -*-
# 2026-12-29 15:00 점검 반영:
#  - 최저가 변동 0건(하락 0 · 신규 최저가 0 · 최저매물 빠짐 0) — 55개 행 최저가 모두 직전(12-29 12:00)과 동일
#    (이매동신3단지 37평 20억 청구공인 302동 5/12층 동향 유지 확인)
#  - 매물 수 675→678건(+3): 까치롯데,선경 27평 22→23 · 신정1단지주공 25평 19→20 · 이매금강 30평 11→12 ·
#    아름5단지풍림 29평 14→15 · 이매성지 31평 22→21(-)
#  - 55개 행 단순평균 21억 1,682→21억 1,689(+7만)
#  - 평균·건수 변동 7행: row-26(까치롯데,선경 27평) · row-28(신정8단지현대성우 25평) · row-13(신정1단지주공 25평) ·
#    row-30(이매금강 30평) · row-41(아름5단지풍림 29평) · row-49(이매성지 31평) · row-109(상록수 27평)
#  - TOP3 갱신 3행: row-37(이매진흥 31평: 2669915843 소멸 → 신규 2670879751 3위) ·
#    row-107(한솔마을 25평: 1위 2669472346 → 신규 2670893418 24억 8,000) ·
#    row-117(올림픽훼밀리타운 31평 104A: 2위 2670840726 → 신규 2670905933 22억 8,000)
#  - TOP3 앵커 중개사 수(회전수) 변동 2행(목록 동일): row-2 2670792090 5→6곳 · row-116 2670684673 21→22곳
#  - 실거래: 09:00 값 유지(하루 1회 09:00 확인 원칙) — gap 변동 없음, KPI 변동 없음
#  - row-23 장미8단지현대 27평(90·91㎡ 합산) TOP3는 기존 90㎡ 목록 유지 규칙대로 변경하지 않음
import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-17/data/raw.jsonl'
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
sub1('Last updated: 2026-12-29 12:00 KST', 'Last updated: 2026-12-29 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-29 09:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-29 12:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,682</div>', '<div class="v" id="k-avg">21억 1,689</div>')
sub1('<b id="c-total">675</b>', '<b id="c-total">678</b>')
sub1('58<small>개 평형 · 675건</small>', '58<small>개 평형 · 678건</small>')

# ---------- 평균·건수 변동 7행 ----------
AC = [
    ('row-26', '18억 364', '18억 565', 22, 23, '1,124'),
    ('row-28', '12억 2,641', '12억 2,594', None, None, None),
    ('row-13', '13억 1,474', '13억 1,800', 19, 20, '1,044'),
    ('row-30', '20억 1,545', '20억 1,833', 11, 12, '588'),
    ('row-41', '19억 9,857', '20억 133', 14, 15, '876'),
    ('row-49', '20억 6,409', '20억 6,333', 22, 21, '168'),
    ('row-109', '26억 577', '26억', None, None, None),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                    '">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 갱신 3행 ----------
TOP = {
    'row-37': ['2670161311', '2670818819', '2670879751'],
    'row-107': ['2670893418', '2667503553', '2668752977'],
    'row-117': ['2670843691', '2670905933', '2670812699'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 2행 ----------
RC = [
    ('row-2', '2670792090', '<span>중개사5곳</span>', '<span>중개사6곳</span>'),
    ('row-116', '2670684673', '<span>중개사21곳</span>', '<span>중개사22곳</span>'),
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
