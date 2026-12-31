# -*- coding: utf-8 -*-
# 2026-12-31 12:00 점검 반영:
#  - 최저가 변동 0 (하락/신규/빠짐 모두 0) → #chg-box 배지만 '직전 점검(12-31 09:00) 대비 변동 없음'
#    (실거래는 09:00 값 유지 — 하루 1회 규칙)
#  - 매물 수 688→689건(+1): 장미8단지현대 30평 14→15 · 까치롯데,선경 27평 22→23 · 푸른마을 25평 26→27
#    / 아름5단지풍림 37평 6→5 · 탑경남 32평 5→4
#  - 55개 행 단순평균 21억 1,458→21억 1,429(-29만)
#  - 평균·건수 변동 7행: row-17 · row-24 · row-26 · row-42 · row-58 · row-104 · row-115
#  - TOP3 목록 갱신 12행: row-17 · row-10 · row-27 · row-35 · row-42 · row-47 · row-52 · row-57
#    · row-104 · row-109 · row-110 · row-117 (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 미변경)
import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-18/data/raw.jsonl'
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
sub1('Last updated: 2026-12-31 09:00 KST', 'Last updated: 2026-12-31 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-30 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-31 09:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,458</div>', '<div class="v" id="k-avg">21억 1,429</div>')
sub1('<b id="c-total">688</b>', '<b id="c-total">689</b>')
sub1('58<small>개 평형 · 688건</small>', '58<small>개 평형 · 689건</small>')

# ---------- 평균·건수 변동 7행 ----------
AC = [
    ('row-17', '17억 9,895', '17억 9,579', None, None, None),
    ('row-24', '16억 893', '16억 833', 14, 15, '2,136'),
    ('row-26', '18억 591', '18억 522', 22, 23, '1,124'),
    ('row-42', '23억 3,333', '23억 4,000', 6, 5, '876'),
    ('row-58', '17억 3,600', '17억 2,000', 5, 4, '64'),
    ('row-104', '22억 6,150', '22억 6,050', None, None, None),
    ('row-115', '23억 2,038', '23억 1,963', 26, 27, '930'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        if sed:
            detail_sub1(rid, '\">%d건 / %s세대</span>' % (no, sed),
                        '\">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 갱신 12행 ----------
TOPS = [
    ('row-17', ['2666679838', '2670176333', '2671082909'], ''),
    ('row-10', ['2669666627', '2670030391', '2671300347'], ''),
    ('row-27', ['2671124143', '2671280604', '2668902341'], ''),
    ('row-35', ['2669611601', '2671101652', '2671218364'], ''),
    ('row-42', ['2667099808', '2668210421', '2668345842'], ''),
    ('row-47', ['2669803638', '2671155959', '2670670873'], ''),
    ('row-52', ['2670795607', '2671292648', '2669581716'], ''),
    ('row-57', ['2670015679', '2671210734', '2670195830'], ''),
    ('row-104', ['2668941555', '2670593262', '2667296271'], ''),
    ('row-109', ['2671292246', '2666586171', '2670075168'], ''),
    ('row-110', ['2671001314', '2671300350', '2669694875'], ''),
    ('row-117', ['2671043228', '2671223365', '2671205957'], ' (104A)'),
]
for rid, arts, sfx in TOPS:
    set_top(rid, arts, sfx)

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
