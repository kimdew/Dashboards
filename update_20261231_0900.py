# -*- coding: utf-8 -*-
# 2026-12-31 09:00 점검 반영:
#  - 최저가 변동 0 (하락/신규/빠짐 모두 0) → #chg-box 배지만 '직전 점검(12-30 18:00) 대비 변동 없음'
#  - 매물 수 694→688건(-6): 아름4단지두산삼호 37평 4→3 · 장미8단지현대 30평 15→14 · 탑경남 27평 7→6
#    · 한솔마을 33평 27→26 · 상록수 27평 26→24 (증가 없음)
#  - 55개 행 단순평균 21억 1,470→21억 1,458(-12만)
#  - 평균·건수 변동 7행: row-20 · row-21 · row-24 · row-13 · row-57 · row-108 · row-109
#  - TOP3 목록 갱신 1행: row-108 한솔마을 33평 (3위 2665043083 → 2669794951)
#    (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 변경하지 않음)
#  - TOP3 앵커 중개사 수 변동 3건: row-11 1위 2671014020 8→7곳 · row-117 1위 2671043228 17→16곳 · 2위 2671118544 17→16곳
#  - 최근 실거래 58개 평형 전수 재확인(하루 1회 09:00):
#    · row-37 이매진흥 31평: 신규 최신거래 2026.11.14 14층 20억 2,000 (직전 최신 2026.11.06 11층 19억 4,000)
#      → 최근 3건 2026.11.14 20억 2,000 · 2026.11.06 19억 4,000 · 2026.06.19 19억 (2026.06.10 20억 1,500 밀림)
#      → gap -1.0% → -5.0%
#    · row-28 신정8단지현대성우 25평: 최근 3건 3번째 2026.12.19 4층 12억 7,500 → 2026.12.19 10층 12억 1,500
#      (최신 대표값 2026.12.25 11억 7,000 3층 그대로, gap -4.3% 그대로)
import json
import re

RAW = '/workspace/handoffs/🏢-09시-아파트-35개-단지-최저-매물-실거래가-점검-7/data/raw.jsonl'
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
sub1('Last updated: 2026-12-30 18:00 KST', 'Last updated: 2026-12-31 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-30 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-30 18:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,470</div>', '<div class="v" id="k-avg">21억 1,458</div>')
sub1('<b id="c-total">694</b>', '<b id="c-total">688</b>')
sub1('58<small>개 평형 · 694건</small>', '58<small>개 평형 · 688건</small>')

# ---------- 평균·건수 변동 7행 ----------
AC = [
    ('row-20', '18억 1,182', '18억 1,136', None, None, None),
    ('row-21', '19억 9,250', '19억 9,000', 4, 3, '1,132'),
    ('row-24', '16억 833', '16억 893', 15, 14, '2,136'),
    ('row-13', '13억 1,666', '13억 1,714', None, None, None),
    ('row-57', '15억 2,000', '15억 1,500', 7, 6, None),
    ('row-108', '27억 6,074', '27억 6,500', 27, 26, '570'),
    ('row-109', '26억', '25억 9,583', 26, 24, '740'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        if sed:
            detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                        '">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 갱신 1행: row-108 한솔마을 33평 ----------
set_top('row-108', ['2670051838', '2665974737', '2669794951'])

# ---------- TOP3 앵커 중개사 수(회전수) 변동 3건 ----------
RC = [
    ('row-11', '2671014020', '<span>중개사8곳</span>', '<span>중개사7곳</span>'),
    ('row-117', '2671043228', '<span>중개사17곳</span>', '<span>중개사16곳</span>'),
    ('row-117', '2671118544', '<span>중개사17곳</span>', '<span>중개사16곳</span>'),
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

# ---------- 실거래: row-37 이매진흥 31평 (신규 최신거래 2026.11.14 20억 2,000) ----------
set_row('row-37',
        '<td class="deals3"><div class="dline"><b>19억 4,000</b> <span class="dmeta">26.11.06·11층</span></div>'
        '<div class="dline"><b>19억</b> <span class="dmeta">26.06.19·17층</span></div>'
        '<div class="dline"><b>20억 1,500</b> <span class="dmeta">26.06.10·15층</span></div></td>',
        '<td class="deals3"><div class="dline"><b>20억 2,000</b> <span class="dmeta">26.11.14·14층</span></div>'
        '<div class="dline"><b>19억 4,000</b> <span class="dmeta">26.11.06·11층</span></div>'
        '<div class="dline"><b>19억</b> <span class="dmeta">26.06.19·17층</span></div></td>')
set_row('row-37', '<td class="gap down">-1.0%</td>', '<td class="gap down">-5.0%</td>')
detail_sub1('row-37',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">19억 4,000 (2026.11.06, 11층)</span></div>\n'
            '                <div class="rrow"><span class="k">최근 3건</span><span class="v">2026.11.06 · 19억 4,000 · 11층</span></div>'
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.06.19 · 19억 · 17층</span></div>'
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.06.10 · 20억 1,500 · 15층</span></div>',
            '<div class="rrow"><span class="k">최근 실거래</span><span class="v">20억 2,000 (2026.11.14, 14층)</span></div>\n'
            '                <div class="rrow"><span class="k">최근 3건</span><span class="v">2026.11.14 · 20억 2,000 · 14층</span></div>'
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.11.06 · 19억 4,000 · 11층</span></div>'
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.06.19 · 19억 · 17층</span></div>')

# ---------- 실거래: row-28 신정8단지현대성우 25평 (최근 3건 3번째 교체) ----------
set_row('row-28',
        '<div class="dline"><b>12억 7,500</b> <span class="dmeta">26.12.19·4층</span></div></td>',
        '<div class="dline"><b>12억 1,500</b> <span class="dmeta">26.12.19·10층</span></div></td>')
detail_sub1('row-28',
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.12.19 · 12억 7,500 · 4층</span></div>',
            '<div class="rrow"><span class="k">&nbsp;</span><span class="v">2026.12.19 · 12억 1,500 · 10층</span></div>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
