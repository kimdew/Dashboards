# -*- coding: utf-8 -*-
# 2027-01-02 12:00 점검 반영:
#  - 최저가 변동 0건(하락·신규·빠짐 상승 모두 없음): 58개 평형 최저가 직전과 동일
#  - 매물 수 677→678건(+1): 신정8단지현대성우 25평 33→32 · 샘터마을 36평 15→16 · 푸른마을 25평 27→28
#  - 55개 행 단순평균 21억 1,307→21억 1,315(+8만)
#  - TOP3 목록 갱신 4행: row-26 까치롯데,선경 27평(#1 교체) · row-110 상록수 30평(#3 교체)
#    · row-116 푸른마을 31평(#2·#3 교체) · row-117 올림픽훼밀리타운 31평 104A(#2 교체)
#    (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 미변경)
#  - TOP3 앵커 중개사 수(회전수) 변동 2건: row-13 #1 2668487230 6→5곳 · row-107 #3 2670963981 2→1곳
#  - 실거래: 하루 1회 09:00 규칙에 따라 2027-01-02 09:00 값 유지(재확인 안 함)
import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-20/data/raw.jsonl'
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


def detail_span(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.end(), h.index('</details>', m.end())


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:120])
    h = h.replace(b, b.replace(old, new, 1), 1)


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
    new_hdr = re.sub(r'TOP \d+', 'TOP %d' % len(arts), hdr)
    new_seg = seg[:k] + new_hdr + after[:a0] + '\n                '.join(anchors) + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2027-01-02 09:00 KST', 'Last updated: 2027-01-02 12:00 KST')
sub1('<span class="chg-badge">직전 점검(18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(09:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,307</div>', '<div class="v" id="k-avg">21억 1,315</div>')
sub1('<b id="c-total">677</b>', '<b id="c-total">678</b>')
sub1('58<small>개 평형 · 677건</small>', '58<small>개 평형 · 678건</small>')

# ---------- 평균·건수 변동 3행 ----------
AC = [
    ('row-28', '12억 2,121', '12억 2,125', 33, 32, '1,239'),
    ('row-113', '27억 7,267', '27억 7,750', 15, 16, '628'),
    ('row-115', '23억 1,963', '23억 1,893', 27, 28, '930'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
    detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                '">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 갱신 4행 ----------
set_top('row-26', ['2700110394', '2666825470', '2670120168'])
set_top('row-110', ['2671346853', '2671001314', '2700075871'])
set_top('row-116', ['2669561007', '2670573056', '2700053305'])
set_top('row-117', ['2671043228', '2671444759', '2671378962'], suffix=' (104A)')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 2건 ----------
RC = [
    ('row-13', '2668487230', '<span>중개사6곳</span>', '<span>중개사5곳</span>'),
    ('row-107', '2670963981', '<span>중개사2곳</span>', ''),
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
