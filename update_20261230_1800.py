# -*- coding: utf-8 -*-
# 2026-12-30 18:00 점검 반영:
#  - 최저가 변동 0 (하락/신규/빠짐 모두 0) → #chg-box 배지만 '직전 점검(12-30 15:00) 대비 변동 없음'
#  - 매물 수 691→694건(+3): 까치롯데,선경 27평 23→22 · 신정7단지상록 33평 7→8 · 이매진흥 31평 13→14 · 한솔마을 33평 25→27
#  - 55개 행 단순평균 21억 1,554→21억 1,470(-84만)
#  - 평균·건수 변동 9행: row-2 · row-26 · row-28 · row-13 · row-15 · row-37 · row-45 · row-108 · row-117
#  - TOP3 목록 갱신 7행: row-2 · row-15 · row-27 · row-30 · row-45 · row-48 · row-117(104A)
#  - TOP3 앵커 중개사 수 변동 1행(목록 동일): row-47 2위 2670196713 3→2곳
#  - 최저 층 배지: row-15 신정7단지상록 33평 19/20층→4/20층 (2668420061 14억 8,000→14억 7,000 동률, 대표매물 교체)
#  - 실거래: 09:00 값 유지(하루 1회 09:00 확인 원칙), gap 변동 없음
#  - row-23 장미8단지현대 27평(90·91㎡ 합산) TOP3는 기존 90㎡ 목록 유지 규칙대로 변경하지 않음
import json
import re

RAW = '/workspace/handoffs/🏢-18시-아파트-35개-단지-최저-매물-점검-18/data/raw.jsonl'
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
sub1('Last updated: 2026-12-30 15:00 KST', 'Last updated: 2026-12-30 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-30 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-30 15:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,554</div>', '<div class="v" id="k-avg">21억 1,470</div>')
sub1('<b id="c-total">691</b>', '<b id="c-total">694</b>')
sub1('58<small>개 평형 · 691건</small>', '58<small>개 평형 · 694건</small>')

# ---------- 평균·건수 변동 9행 ----------
AC = [
    ('row-2', '17억 7,143', '17억 6,429', None, None, None),
    ('row-26', '18억 565', '18억 591', 23, 22, '1,124'),
    ('row-28', '12억 2,273', '12억 2,121', None, None, None),
    ('row-13', '13억 1,762', '13억 1,666', None, None, None),
    ('row-15', '15억 3,929', '15억 3,563', 7, 8, '670'),
    ('row-37', '20억 1,923', '20억 1,929', 13, 14, '828'),
    ('row-45', '20억 2,500', '20억', None, None, None),
    ('row-108', '27억 6,960', '27억 6,074', 25, 27, '570'),
    ('row-117', '24억 5,058', '24억 5,143', None, None, None),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                    '">%d건 / %s세대</span>' % (nn, sed))

# ---------- 최저 층 배지 1행 (대표매물 교체, 최저가 동일) ----------
set_row('row-15', '<span class="flr">19/20층</span>', '<span class="flr">4/20층</span>')

# ---------- TOP3 갱신 7행 ----------
TOP = {
    'row-2': ['2670655333', '2670792090', '2666178465'],
    'row-15': ['2668420061', '2668738291', '2666999437'],
    'row-27': ['2669376203', '2671124143', '2668902341'],
    'row-30': ['2666122453', '2669494768', '2671143727'],
    'row-45': ['2669908785', '2671135633'],
    'row-48': ['2670698677', '2670626229', '2671124574'],
    'row-117': ['2671043228', '2671118544', '2671103681'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 1행 ----------
RC = [
    ('row-47', '2670196713', '<span>중개사3곳</span>', '<span>중개사2곳</span>'),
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
