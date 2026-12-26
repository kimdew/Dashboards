# -*- coding: utf-8 -*-
# 2026-12-26 18:00 점검 반영:
#  - 최저가 변동 없음 (55개 행 최저가 15:00과 동일, 실거래 값 유지)
#  - 신정8단지현대성우 25평: n 29→30 (82A 21→22), avg 12억 2,465→12억 2,550
#  - 올림픽훼밀리타운 31평: n 35→36 (103B 16→17, 신규 233,000 2670437007), avg 24억 6,143→24억 5,889
#    (104A 19건 avg 24억 5,526→24억 5,737)
#  - 푸른마을 31평 TOP3 갱신: 2위 2670067712 · 3위 신규 2670449766 (23억, 110동 1/13층 동향, 가이드(단지내), 11곳, 확인 26.12.26)
#    직전 2위 2669899051은 소멸
#  - 총 실매물 674→676건, 전체 매물평균 21억 1,992→21억 1,989
import json
import re

RAW = '/workspace/handoffs/🏢-18시-아파트-35개-단지-최저-매물-점검-14/data/raw.jsonl'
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


def set_top(rid, arts):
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
    anchors = [anchor(a, r, ' (104A)' if rid == 'row-117' else '') for r, a in enumerate(arts, 1)]
    new_seg = seg[:k] + hdr + after[:a0] + '\n                '.join(anchors) + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-26 15:00 KST', 'Last updated: 2026-12-26 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-26 12:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-26 15:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 1,992</div>', '<div class="v" id="k-avg">21억 1,989</div>')
sub1('<span class="chip">실매물 <b id="c-total">674</b>건</span>',
     '<span class="chip">실매물 <b id="c-total">676</b>건</span>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 674건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 676건</small></div>')

# ---------- 건수·평균 변동 행 (최저가·gap·TOP3 변동 없음) ----------
# row-28 신정8단지현대성우 25평: 29→30건, avg 12억 2,465→12억 2,550
set_row('row-28', '<td class="price avg">12억 2,465</td>', '<td class="price avg">12억 2,550</td>')
set_row('row-28', '<td class="hh n">29건</td>', '<td class="hh n">30건</td>')
detail_sub1('row-28', '29건 / 1,239세대', '30건 / 1,239세대')

# row-117 올림픽훼밀리타운 31평: 35→36건, avg 24억 6,143→24억 5,889
set_row('row-117', '<td class="price avg">24억 6,143</td>', '<td class="price avg">24억 5,889</td>')
set_row('row-117', '<td class="hh n">35건</td>', '<td class="hh n">36건</td>')
detail_sub1('row-117', '35건 / 4,494세대', '36건 / 4,494세대')
detail_sub1('row-117', '103B(16건·최저 23억)', '103B(17건·최저 23억)')

# ---------- TOP3 갱신 ----------
set_top('row-116', ['2669561007', '2670067712', '2670449766'])

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
