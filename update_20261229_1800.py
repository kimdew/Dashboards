# -*- coding: utf-8 -*-
# 2026-12-29 18:00 점검 반영:
#  - 최저가 하락 1건(신규 최저가): 상록수 30평 27억 9,000 → 27억 5,000 (-4,000만)
#    신규 매물 2670951321 (205동 4/5층 남향, 고려부동산공인중개사사무소, 중개사 3곳, 확인 26.12.29)
#  - 매물 수 678→684건(+6): 이매한신 25평 17→18 · 아름4단지두산삼호 30평 21→22 · 장미8단지현대 30평 14→15 ·
#    이매금강 36평 2→3 · 상록수 30평 13→14 · 샘터마을 36평 11→12
#  - 55개 행 단순평균 21억 1,689→21억 1,646(-43만)
#  - 평균·건수 변동 10행: row-17 · row-20 · row-10 · row-24 · row-28 · row-15 · row-31 · row-107 · row-110 · row-113
#  - TOP3 목록 갱신 7행: row-3(이매삼성 32평) · row-7(장미1단지동부 26평) · row-24(장미8단지현대 30평) ·
#    row-31(이매금강 36평) · row-57(탑경남 27평) · row-107(한솔마을 25평) · row-110(상록수 30평)
#  - TOP3 앵커 중개사 수 변동 1행: row-30(이매금강 30평) 2위 2669494768 3→4곳
#  - 최저 층 배지: row-110 상록수 30평 중/5층→4/5층 · gap -0.4%→-1.8%
#  - 실거래: 09:00 값 유지(하루 1회 09:00 확인 원칙)
#  - row-23 장미8단지현대 27평(90·91㎡ 합산) TOP3는 기존 90㎡ 목록 유지 규칙대로 변경하지 않음(합산 최저 14억 3,000 유지)
import json
import re

RAW = '/workspace/handoffs/🏢-18시-아파트-35개-단지-최저-매물-점검-17/data/raw.jsonl'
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
sub1('Last updated: 2026-12-29 15:00 KST', 'Last updated: 2026-12-29 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-29 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-29 15:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,689</div>', '<div class="v" id="k-avg">21억 1,646</div>')
sub1('<b id="c-total">678</b>', '<b id="c-total">684</b>')
sub1('58<small>개 평형 · 678건</small>', '58<small>개 평형 · 684건</small>')

CHG_ITEM = ('<li class="chg-item"><a class="nm" href="#row-110">상록수 30평</a>'
            '<span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">27억 9,000 → <b>27억 5,000</b> · 205동 4/5층 남향 101㎡ '
            '(고려부동산공인중개사사무소, 중개사 3곳, 확인 26.12.29 신규; 「31, 남향, 올수리, 입주가능, 지분많은 재건축 추진」 — '
            '신규 최저 매물 2670951321 진입. 27억 5,000 동일가 1건, 직전 최저 203동 중/5층 남향 '
            '리치골드공인중개사사무소 27억 9,000(2669694875, 확인 26.12.22)은 2위로 밀리고 '
            '3위 203동 1/5층 남향 강남공인중개사사무소 28억(2669078404)은 목록에서 사라짐. '
            '매물 13→14건, 평균 29억 5,692 → 29억 4,214, 실거래 28억 대비 -0.4% → -1.8%)</span>'
            '<span class="chg-diff down">-4,000만</span>'
            '<span class="chg-time">12-29 18:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n', '<ul class="chg-list">\n' + CHG_ITEM)

# ---------- 평균·건수 변동 10행 ----------
AC = [
    ('row-17', '17억 9,529', '17억 9,722', 17, 18, '1,184'),
    ('row-20', '18억 1,286', '18억 1,182', 21, 22, '1,132'),
    ('row-10', '14억 9,000', '14억 8,875', None, None, None),
    ('row-24', '16억 1,107', '16억 833', 14, 15, '2,136'),
    ('row-28', '12억 2,594', '12억 2,688', None, None, None),
    ('row-15', '15억 3,357', '15억 3,929', None, None, None),
    ('row-31', '22억 7,500', '22억 8,333', 2, 3, '588'),
    ('row-107', '25억 1,400', '25억 1,300', None, None, None),
    ('row-110', '29억 5,692', '29억 4,214', 13, 14, '740'),
    ('row-113', '27억 8,545', '27억 6,583', 11, 12, '628'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                    '">%d건 / %s세대</span>' % (nn, sed))

# ---------- row-110 상록수 30평 최저가 하락 + 층 배지 + gap ----------
set_row('row-110', '<td class="price min">27억 9,000 <span class="flr">중/5층</span></td>',
        '<td class="price min">27억 5,000 <span class="flr">4/5층</span></td>')
set_row('row-110', '<td class="gap down">-0.4%</td>', '<td class="gap down">-1.8%</td>')
detail_sub1('row-110', '<span class="k">최저 호가 − 실거래</span><span class="v">-0.4%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-1.8%</span>')

# ---------- TOP3 갱신 7행 ----------
TOP = {
    'row-3': ['2670811246', '2670920853', '2668764226'],
    'row-7': ['2667451355', '2668257909', '2670944077'],
    'row-24': ['2668026438', '2670945940', '2670727453'],
    'row-31': ['2670674399', '2665192720', '2670932111'],
    'row-57': ['2670015679', '2670940744', '2670195830'],
    'row-107': ['2670893418', '2670934498', '2668752977'],
    'row-110': ['2670951321', '2669694875', '2666439369'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, '')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 1행 ----------
RC = [
    ('row-30', '2669494768', '<span>중개사3곳</span>', '<span>중개사4곳</span>'),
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
