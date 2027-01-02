# -*- coding: utf-8 -*-
# 2027-01-02 15:00 점검 반영:
#  - 최저가 하락 1건(신규 최저가): 수서한아름 36평 26억 → 25억 9,000 (-1,000만)
#    신규 매물 2700154578 · 104동 중/11층 남향 120㎡ · 현대제일공인중개사사무소 (확인 27.01.02)
#  - 매물 수 678→679건(+1): 강남데시앙포레 25평 19→20
#  - 55개 행 단순평균 21억 1,315→21억 1,320(+5만)
#  - 평균·건수 변동 2행: row-103 수서한아름 36평(avg 27억 7,684→27억 7,263) · row-104 강남데시앙포레 25평(avg 22억 5,316→22억 6,050, n 19→20)
#  - 최저 층 배지: row-103 3/11층→중/11층 · gap +8.3%→+7.9%
#  - TOP3 목록 갱신 1행: row-103 (신규 2700154578 1위 · 2670014293 2위 · 2670059625 3위, 2671050579 밀림)
#    (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 미변경; row-54 소개문 원문만 변경 미반영; row-11 '탑층' 표기 유지)
#  - TOP3 앵커 중개사 수 변동 없음
#  - 실거래: 하루 1회 09:00 규칙에 따라 2027-01-02 09:00 값 유지(재확인 안 함)
import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-21/data/raw.jsonl'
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
    new_hdr = re.sub(r'TOP \d+', 'TOP %d' % len(arts), hdr)
    new_seg = seg[:k] + new_hdr + after[:a0] + '\n                '.join(anchors) + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2027-01-02 12:00 KST', 'Last updated: 2027-01-02 15:00 KST')
sub1('<span class="chg-badge">직전 점검(09:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,315</div>', '<div class="v" id="k-avg">21억 1,320</div>')
sub1('<b id="c-total">678</b>', '<b id="c-total">679</b>')
sub1('58<small>개 평형 · 678건</small>', '58<small>개 평형 · 679건</small>')

# ---------- #chg-box: 새 변동 항목 맨 위 추가, 기본 3건 유지(가장 오래된 1건 접힘 맨 위로) ----------
CHG_ITEM = ('<li class="chg-item"><a class="nm" href="#row-103">수서한아름 36평</a>'
            '<span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">26억 → <b>25억 9,000</b> · 104동 중/11층 남향 120㎡ (현대제일공인중개사사무소, 확인 27.01.02)</span>'
            '<span class="chg-diff down">-1,000만</span>'
            '<span class="chg-time">01-02 15:00 점검</span></li>')

i0 = h.index('\n      <ul class="chg-list">\n') + len('\n      <ul class="chg-list">\n')
i1 = h.index('\n      </ul>\n      <details class="chg-more">', i0)
lines = [l for l in h[i0:i1].split('\n') if l.strip()]
assert len(lines) == 3, len(lines)
moved = lines.pop()
new_default = CHG_ITEM + '\n' + '\n'.join(lines)
h = h[:i0] + new_default + h[i1:]
j0 = h.index('        <ul class="chg-list">\n') + len('        <ul class="chg-list">\n')
h = h[:j0] + moved + '\n' + h[j0:]
sub1('이전 변동 기록 더보기 (76건)', '이전 변동 기록 더보기 (77건)')

# ---------- 평균·건수 변동 2행 ----------
AC = [
    ('row-103', '27억 7,684', '27억 7,263', None, None, None),
    ('row-104', '22억 5,316', '22억 6,050', 19, 20, '787'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        if sed:
            detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                        '">%d건 / %s세대</span>' % (nn, sed))

# ---------- row-103 수서한아름 36평 최저가 하락 + 층 배지 + gap ----------
set_row('row-103', '<td class="price min">26억 <span class="flr">3/11층</span></td>',
        '<td class="price min">25억 9,000 <span class="flr">중/11층</span></td>')
set_row('row-103', '<td class="gap up">+8.3%</td>', '<td class="gap up">+7.9%</td>')
detail_sub1('row-103', '<span class="k">최저 호가 − 실거래</span><span class="v">+8.3%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">+7.9%</span>')

# ---------- TOP3 갱신 1행 ----------
TOPS = [
    ('row-103', ['2700154578', '2670014293', '2670059625'], ''),
]
for rid, arts, sfx in TOPS:
    set_top(rid, arts, sfx)

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
