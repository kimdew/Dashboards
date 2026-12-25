# -*- coding: utf-8 -*-
import re

p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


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
    assert seg.count(old) == 1, (rid, seg.count(old), old[:90])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


def detail_replace_warn(rid, new_inner):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    m = re.search(r'<div class="warn">(.*?)</div>', seg, re.S)
    assert m, rid
    seg2 = seg[:m.start()] + '<div class="warn">' + new_inner + '</div>' + seg[m.end():]
    h = h[:i] + seg2 + h[j:]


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


def anchor(t, rank):
    price, fl, dr, bn, no, rn, rc, cf, ft = t
    rk = '' if rank == 1 else ' g'
    loc = '%s · %s층 · %s' % (bn, fl, dr)
    return ANCHOR_TPL.format(c=CUR_C[0], art=no, rk=rk, rank=rank, price=pk(price), loc=loc,
                             feat=feats(ft), meta=metas(rn, rc, cf))


CUR_C = ['']


def set_top(rid, toplist):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index('최저가 매물 TOP ')
    after = seg[k:]
    a0 = after.index('<a class="deal deal-link"')
    last = None
    for mm in re.finditer(r'<a class="deal deal-link".*?</a>', after, re.S):
        last = mm
    assert last, rid
    anchors = [anchor(t, r) for r, t in enumerate(toplist, 1)]
    new_block = '\n                '.join(anchors)
    new_seg = seg[:k] + after[:a0] + new_block + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-24 18:00 KST', 'Last updated: 2026-12-25 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-24 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-24 18:00) 대비 변동 없음</span>')
sub1('<b id="c-total">701</b>', '<b id="c-total">687</b>')
sub1('<div class="v" id="k-avg">21억 2,136</div>', '<div class="v" id="k-avg">21억 2,070</div>')
sub1('58<small>개 평형 · 701건</small>', '58<small>개 평형 · 687건</small>')

# ---------- 평균·건수 변동 행 ----------
AC = [
    ('row-18', '20억 1,600', '20억 2,000', 15, 12, '1,184'),
    ('row-8', '16억 2,714', '16억 1,667', 7, 6, '1,134'),
    ('row-11', '16억 9,000', '16억 8,857', 8, 7, '1,082'),
    ('row-13', '13억 1,263', '13억 1,278', 19, 18, '1,044'),
    ('row-37', '20억 2,267', '20억 1,786', 15, 14, '828'),
    ('row-41', '20억 250', '20억 67', 16, 15, '876'),
    ('row-53', '25억 3,889', '25억 4,286', 9, 7, '388'),
    ('row-110', '29억 4,938', '29억 3,385', 16, 13, '740'),
    ('row-116', '25억 2,000', '25억 818', 12, 11, '930'),
    ('row-117', '24억 6,486', '24억 6,629', 35, 35, None),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no != nn:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '<span class="v">%d건 / %s세대</span>' % (no, sed), '<span class="v">%d건 / %s세대</span>' % (nn, sed))

# ---------- TOP3 갱신 (매물 사라짐) ----------
CUR_C[0] = '2578'
set_top('row-18', [
    [190000, '1/20', '남동향', '201동', '2667907795', '친절한공인중개사사무소', 3, '20261214', '최근샷시포함전체특올수리,초중고인접,교통,생활인프라최고'],
    [200000, '17/23', '남동향', '204동', '2668146020', '한양공인중개사사무소', 2, '20261215', '33.주차,교통좋은단지,주인수리로깨끗,라인좋아요'],
    [200000, '저/23', '남동향', '202동', '2668777159', '판교스타공인중개사사무소', 1, '20261217', '서현역 도보권 대단지, 채광 좋은 로열동 이매촌 통합재'],
])
CUR_C[0] = '2440'
set_top('row-53', [
    [245000, '5/9', '동향', '705동', '2669639816', '희망공인중개사사무소', 6, '20261222', '입주, 선호단지,샷시포함특올수리,gtx초역등4역세권,전'],
    [250000, '7/9', '동향', '705동', '2666021929', '도우미공인중개사사무소', 2, '20261204', '샷시포함올수리 입주일협의 투자성우수 거주만족도최상'],
    [250000, '7/9', '동향', '705동', '2668041492', '효성공인중개사사무소', 1, '20261214', '샷시포함확장올수리,GTX초역세권,입주일협의가능'],
])

# ---------- 실거래 갱신 ----------
# (date, price(만원), floor, 이상거래)
TX = {
    'row-7': [('2026-11-07', 154000, 4, False), ('2026-08-10', 153000, 12, False), ('2026-04-13', 131000, 2, False)],
    'row-8': [('2026-12-22', 142500, 1, True), ('2026-12-01', 172000, 15, False), ('2026-11-17', 161000, 2, False)],
    'row-10': [('2026-12-11', 148000, 1, False), ('2026-04-28', 125000, 5, False), ('2026-04-23', 125500, 2, False)],
    'row-13': [('2026-12-22', 132500, 9, False), ('2026-12-12', 118000, 1, False), ('2026-12-10', 130500, 15, False)],
    'row-5': [('2026-11-11', 181000, 3, False), ('2026-11-09', 130000, 4, True), ('2026-10-01', 185000, 13, False)],
    'row-54': [('2026-11-21', 211000, 15, False), ('2026-11-18', 210000, 2, False), ('2026-07-10', 206000, 7, False)],
    'row-56': [('2026-12-02', 172500, 5, False), ('2026-07-04', 160000, 1, False), ('2026-05-05', 155500, 3, False)],
    'row-109': [('2026-08-10', 274000, 5, False), ('2026-04-30', 265000, 2, False), ('2026-04-27', 215000, 2, True)],
    'row-111': [('2026-07-09', 230000, 4, True), ('2026-05-12', 295000, 1, False), ('2026-05-08', 284500, 3, False)],
    'row-113': [('2026-05-16', 279000, 12, False), ('2026-03-25', 270000, 12, False), ('2025-03-22', 240000, 2, False)],
    'row-114': [('2026-08-31', 308000, 8, False), ('2026-08-29', 315000, 8, False), ('2026-01-15', 305000, 4, False)],
    'row-115': [('2026-09-23', 220000, 1, False), ('2026-09-22', 227500, 3, False), ('2026-07-11', 227000, 3, False)],
    'row-105': [('2026-10-02', 247000, 4, False), ('2026-09-04', 255000, 5, False), ('2026-05-30', 245000, 11, False)],
    'row-106': [('2025-12-09', 212000, 6, False), ('2025-11-01', 237500, 11, False), ('2025-09-26', 229000, 5, False)],
    'row-104': [('2026-10-03', 228700, 3, False), ('2026-05-08', 208000, 1, False), ('2025-07-04', 178000, 10, False)],
    'row-116': [('2026-11-23', 238000, 1, False), ('2026-09-29', 246500, 2, False), ('2026-09-17', 260000, 14, False)],
    'row-17': [('2026-12-07', 178000, 8, False), ('2026-11-20', 183000, 24, False), ('2026-10-28', 171500, 1, False)],
    'row-20': [('2026-12-05', 174000, 2, False), ('2026-11-21', 179000, 3, False), ('2026-10-29', 177000, 3, False)],
    'row-26': [('2026-11-03', 175000, 8, False), ('2026-09-28', 180000, 8, False), ('2026-09-16', 178000, 5, False)],
    'row-28': [('2026-12-19', 127500, 4, False), ('2026-12-11', 124000, 9, False), ('2026-12-04', 120500, 15, False)],
}

# 각 행의 최신 최저매물가 (만원) — gap 계산
MINP = {'row-7': 150000, 'row-8': 158000, 'row-10': 145000, 'row-13': 125000, 'row-5': 180000,
        'row-54': 203000, 'row-56': 178000, 'row-109': 249000, 'row-111': None, 'row-113': 269000,
        'row-114': 288000, 'row-115': 224000, 'row-105': 240000, 'row-106': 235000,
        'row-104': 208000, 'row-116': 229000, 'row-17': 175000, 'row-20': 176000,
        'row-26': 172000, 'row-28': 112000}

# rows whose 최근 실거래/최근 3건 block must be replaced (existing block present)
HAS_BLOCK = ['row-7', 'row-8', 'row-10', 'row-13', 'row-5', 'row-54', 'row-56', 'row-104', 'row-116',
             'row-17', 'row-20', 'row-26', 'row-28']
# rows with no 최근 실거래 at all (이 평형 거래 없음)
NOBLOCK = ['row-109', 'row-111', 'row-113', 'row-114', 'row-115', 'row-105', 'row-106']
# TOUCH_GAP: rows whose "최저 호가 − 실거래" rrow needs add/replace
NEWGAP = ['row-7', 'row-8', 'row-10', 'row-13', 'row-56', 'row-109', 'row-113', 'row-114', 'row-115', 'row-105', 'row-106']


def build_deals3(deals):
    out = '<td class="deals3">'
    for d, pr, fl, badge in deals:
        b = ' <span class="out">이상거래</span>' if badge else ''
        out += '<div class="dline"><b>%s</b>%s <span class="dmeta">%s·%d층</span></div>' % (pk(pr), b, d[2:].replace('-', '.'), fl)
    out += '</td>'
    return out


def build_recent(deals):
    d, pr, fl, badge = deals[0]
    return '<div class="rrow"><span class="k">최근 실거래</span><span class="v">%s (%s, %d층)</span></div>' % (pk(pr), d.replace('-', '.'), fl)


def build_three(deals, badge_html=True):
    parts = []
    for n, (d, pr, fl, badge) in enumerate(deals):
        k = '최근 3건' if n == 0 else '&nbsp;'
        val = '%s · %s%s · %d층' % (d.replace('-', '.'), pk(pr), (' <span class="out">이상거래</span>' if badge else ''), fl)
        parts.append('<div class="rrow"><span class="k">%s</span><span class="v">%s</span></div>' % (k, val))
    return ''.join(parts)


def gap_of(rid):
    mp = MINP[rid]
    if mp is None:
        return None
    latest = TX[rid][0][1]
    pct = (mp - latest) * 100.0 / latest
    return round(pct + 0.0, 1) if pct < 0 else round(pct, 1), mp - latest


for rid, deals in TX.items():
    set_row(rid, re.search(r'<td class="deals3">.*?</td>', rowblock(rid), re.S).group(0), build_deals3(deals))
    # detail: 최근 실거래 + 최근 3건
    if rid in HAS_BLOCK:
        i, j = detail_span(rid)
        seg = h[i:j]
        m = re.search(r'<div class="rrow"><span class="k">최근 실거래</span><span class="v">.*?</span></div>', seg, re.S)
        assert m, (rid, 'recent')
        seg = seg[:m.start()] + build_recent(deals) + seg[m.end():]
        m2 = re.search(r'<div class="rrow"><span class="k">최근 3건</span>.*?(?=<div class="rrow"><span class="k">(?!&nbsp;))', seg, re.S)
        assert m2, (rid, 'three')
        seg = seg[:m2.start()] + build_three(deals) + seg[m2.end():]
        h = h[:i] + seg + h[j:]
    else:
        old = '<div class="rrow"><span class="k">최근 실거래</span><span class="v">이 평형 거래 없음</span></div>'
        detail_sub1(rid, old, build_recent(deals) + build_three(deals))

    # gap cell + gap rrow
    g = gap_of(rid)
    if g is not None and rid in NEWGAP:
        pct, diff = g
        cls = 'gap up' if pct > 0 else ('gap down' if pct < 0 else 'gap')
        s = '%+.1f%%' % pct if pct != 0 else '0.0%'
        bc = re.search(r'<td class="gap[^"]*">[^<]*</td>', rowblock(rid))
        assert bc, rid
        set_row(rid, bc.group(0), '<td class="%s">%s</td>' % (cls, s))
        val = '%s,000 (%+.1f%%)' % (format(diff, ','), pct) if abs(diff) >= 1000 else '%+d (%+.1f%%)' % (diff, pct)
        # 정확한 표기: diff 그대로
        val = '{:,} ({:+.1f}%)'.format(diff, pct)
        i, j = detail_span(rid)
        seg = h[i:j]
        gm = re.search(r'<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">.*?</span></div>', seg, re.S)
        newrow = '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">%s</span></div>' % val
        if gm:
            seg = seg[:gm.start()] + newrow + seg[gm.end():]
        else:
            anchor_s = '<div class="rrow"><span class="k">매물 수'
            k = seg.index(anchor_s)
            seg = seg[:k] + newrow + seg[k:]
        h = h[:i] + seg + h[j:]

# ---------- warn 문구 정리 ----------
detail_replace_warn('row-109', '2026.12.25 09:00 실거래 전수 확인에서 이 평형(90.12㎡) 거래가 확인됐습니다(최근 2026.08.10 5층 27억 4,000).')
detail_replace_warn('row-111', '90.35㎡ 타입은 매매 매물이 없습니다. 새 매물이 올라오면 알려 드립니다. (2026.12.25 실거래 확인: 최근 2026.07.09 4층 23억 직거래, 중개거래 최근 2026.05.12 1층 29억 5,000)')
detail_replace_warn('row-113', '2026.12.25 09:00 실거래 전수 확인에서 이 평형(119.77㎡) 거래가 확인됐습니다(최근 2026.05.16 12층 27억 9,000).')
detail_replace_warn('row-114', '2026.12.25 09:00 실거래 전수 확인에서 이 평형(121.11㎡) 거래가 확인됐습니다(최근 2026.08.31 8층 30억 8,000).')
detail_replace_warn('row-115', '82.14㎡는 floor 기준 24.8평이지만 신정8단지현대성우 82㎡(25평) 기준에 맞춰 25평으로 포함했습니다. 2026.12.25 09:00 실거래 전수 확인에서 이 평형 거래가 확인됐습니다(최근 2026.09.23 1층 22억).')
detail_replace_warn('row-105', '2026.12.25 09:00 실거래 전수 확인에서 이 평형(114A·114C) 거래가 확인됐습니다(최근 2026.10.02 4층 24억 7,000).')
detail_replace_warn('row-106', '2026.12.25 09:00 실거래 전수 확인에서 이 평형(116B) 거래가 확인됐습니다(최근 2025.12.09 6층 21억 2,000).')
detail_replace_warn('row-10', '2026.12.11 1층 14억 8,000 실거래가 신규 반영됐습니다. 최저 호가 14억 5,000과의 차이는 -2.0%입니다.')
detail_replace_warn('row-54', '2026.11.21 15층 21억 1,000 · 11.18 2층 21억 최근 거래로, 최저 호가 20억 3,000보다 실거래가 높습니다. 그다음은 2026.07.10 7층 20억 6,000입니다.')
detail_replace_warn('row-5', '2026.11.11 3층 <b>18억 1,000</b> 실거래가 반영돼 있습니다. 11.09 4층 13억 거래는 12.08 내역에서 빠졌다가 2026.12.25 재확인에서 다시 표시돼(이상거래) 포함했습니다.')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
