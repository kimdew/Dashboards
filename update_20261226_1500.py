# -*- coding: utf-8 -*-
# 2026-12-26 15:00 점검 반영:
#  - 삼익 26평 최저가 하락 22억 → 21억 9,000 (신규 2670390526, 405동 저/15층 남향, 미래원공인중개사사무소, 확인 26.12.26)
#    n 27→28, avg 23억 9,593→23억 8,857, gap -4.3%→-4.8%, TOP3 교체
#  - 신정8단지현대성우 25평 n 30→29 (-1), avg 12억 2,383→12억 2,465 (최저·gap·TOP3 동일)
#  - 올림픽훼밀리타운 31평 avg 24억 6,343→24억 6,143 (104A avg 24억 5,895→24억 5,526; 35건 유지)
#  - 이매삼성 27평 TOP3 3위 교체: 2669823935 → 2670405903 (17억 9,000, 1017동 3/13층 남향, 원공인중개사사무소, 16곳, 확인 26.12.26)
#  - 총 실매물 674건 유지, 전체 매물평균 21억 2,007→21억 1,992
import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-14/data/raw.jsonl'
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


def metas(rn, rc, cf):
    ms = [rn]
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


def set_top(rid, arts, new_n=None):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index('최저가 매물 TOP ')
    hdr_end = seg.index('</h4>', k)
    hdr = seg[k:hdr_end]
    if new_n is not None:
        hdr = re.sub(r'TOP \d+', 'TOP %d' % new_n, hdr)
    after = seg[hdr_end:]
    a0 = after.index('<a class="deal deal-link"')
    last = None
    for mm in re.finditer(r'<a class="deal deal-link".*?</a>', after, re.S):
        last = mm
    assert last, rid
    anchors = [anchor(a, r, ' (104A)' if rid == 'row-117' else '') for r, a in enumerate(arts, 1)]
    new_seg = seg[:k] + hdr + after[:a0] + '\n                '.join(anchors) + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-26 12:00 KST', 'Last updated: 2026-12-26 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-26 09:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-26 12:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 2,007</div>', '<div class="v" id="k-avg">21억 1,992</div>')

# ---------- chg-list (실제 최저가 변동만 추가) ----------
chg_items = [
    ('<li class="chg-item"><a class="nm" href="#row-101">삼익 26평</a><span class="chg-tag down">최저가 하락</span>'
     '<span class="chg-val">22억 → <b>21억 9,000</b> · 405동 저/15층 남향 86㎡ '
     '(미래원공인중개사사무소, 확인 26.12.26 신규; 「내부 부분수리 되어 컨디션 깔끔 투자추천」 — '
     '신규 최저 매물 2670390526 진입. 21억 9,000 동일가 1건, 직전 최저 403동 저/15층 남향 제일공인중개사사무소 22억(2667334544)은 2위로 밀림. '
     '22억 동일가 3건 — 403동 제일 2667334544 · 405동 남서울부동산중개법인주식회사 2668521489 · 405동 제일공인중개사사무소 2670020463. '
     '매물 27→28건, 평균 23억 9,593 → 23억 8,857, 실거래 23억 대비 -4.3% → -4.8%)</span>'
     '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-26 15:00 점검</span></li>\n'),
]
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + ''.join(chg_items))

# ---------- 최저가·평균·건수 변동 행 ----------
# row-101 삼익 26평
set_row('row-101', '<td class="price min">22억 <span class="flr">저/15층</span></td>',
        '<td class="price min">21억 9,000 <span class="flr">저/15층</span></td>')
set_row('row-101', '<td class="price avg">23억 9,593</td>', '<td class="price avg">23억 8,857</td>')
set_row('row-101', '<td class="gap down">-4.3%</td>', '<td class="gap down">-4.8%</td>')
set_row('row-101', '<td class="hh n">27건</td>', '<td class="hh n">28건</td>')
detail_sub1('row-101', '<span class="k">최저 호가 − 실거래</span><span class="v">-4.3%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-4.8%</span>')
detail_sub1('row-101', '27건 / 645세대', '28건 / 645세대')

# row-28 신정8단지현대성우 25평
set_row('row-28', '<td class="price avg">12억 2,383</td>', '<td class="price avg">12억 2,465</td>')
set_row('row-28', '<td class="hh n">30건</td>', '<td class="hh n">29건</td>')
detail_sub1('row-28', '30건 / 1,239세대', '29건 / 1,239세대')

# row-117 올림픽훼밀리타운 31평
set_row('row-117', '<td class="price avg">24억 6,343</td>', '<td class="price avg">24억 6,143</td>')

# ---------- TOP3 갱신 ----------
TOP = {
    'row-2': ['2670002725', '2670064586', '2670405903'],
    'row-101': ['2670390526', '2667334544', '2668521489'],
}
for rid, arts in TOP.items():
    set_top(rid, arts)

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len, 'top3 rows', len(TOP))
