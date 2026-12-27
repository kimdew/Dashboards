# -*- coding: utf-8 -*-
# 2026-12-27 09:00 점검 반영:
#  - 최저매물 빠짐 1건: 이매금강 36평 22억 5,000 → 23억 (+5,000만, 2664269659 소멸, 남은 매물 1건)
#  - 최저가 하락 0건 · 신규 최저가 0건
#  - 평균·건수 변동 4행 + 이매금강 36평
#  - TOP3 갱신 2행: row-24(장미8단지현대 30평 2·3위 교체), row-31(이매금강 36평 1건)
#  - 실거래 58개 평형 전수 재확인: 대표값·최근 3건 변동 없음
#  - 총 실매물 676→669건, 55개 행 단순평균 21억 1,989→21억 2,008
import json
import re

RAW = '/workspace/handoffs/🏢-09시-아파트-35개-단지-최저-매물-실거래가-점검-3/data/raw.jsonl'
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
    anchors = [anchor(a, r) for r, a in enumerate(arts, 1)]
    new_seg = seg[:k] + hdr + after[:a0] + '\n                '.join(anchors) + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-26 18:00 KST', 'Last updated: 2026-12-27 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-26 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-26 18:00) 대비 최저매물 빠짐 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,989</div>', '<div class="v" id="k-avg">21억 2,008</div>')
sub1('<span class="chip">실매물 <b id="c-total">676</b>건</span>',
     '<span class="chip">실매물 <b id="c-total">669</b>건</span>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 676건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 669건</small></div>')

# ---------- chg-list: 이매금강 36평 최저매물 빠짐 ----------
CHG = ('<li class="chg-item"><a class="nm" href="#row-31">이매금강 36평</a>'
       '<span class="chg-tag up">최저매물 빠짐</span>'
       '<span class="chg-val">22억 5,000 → <b>23억</b> · 106동 9/15층 남동향 119㎡ '
       '(청구공인중개사 사무소, 확인 26.12.01; 직전 최저 106동 1/15층 남동향 22억 5,000 '
       '집토스부동산중개송파본점(2664269659, 집주인 등록) 매물이 목록에서 사라져 최저가 23억으로 상승. '
       '남은 매물 1건. 매물 2→1건, 평균 22억 7,500 → 23억, 실거래 18억 4,500 대비 +22.0% → +24.7%)</span>'
       '<span class="chg-diff up">+5,000만</span><span class="chg-time">12-27 09:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n', '<ul class="chg-list">\n' + CHG)

# ---------- row-24 장미8단지현대 30평: 15→13건 ----------
set_row('row-24', '<td class="price avg">16억 1,367</td>', '<td class="price avg">16억 1,346</td>')
set_row('row-24', '<td class="hh n">15건</td>', '<td class="hh n">13건</td>')
detail_sub1('row-24', '15건 / 2,136세대', '13건 / 2,136세대')

# ---------- row-31 이매금강 36평: 최저 22억 5,000→23억, 2→1건 ----------
set_row('row-31', '<td class="price min">22억 5,000 <span class="flr warn-flr">1/15층</span></td>',
        '<td class="price min">23억 <span class="flr">9/15층</span></td>')
set_row('row-31', '<td class="price avg">22억 7,500</td>', '<td class="price avg">23억</td>')
set_row('row-31', '<td class="gap up">+22.0%</td>', '<td class="gap up">+24.7%</td>')
set_row('row-31', '<td class="hh n">2건</td>', '<td class="hh n">1건</td>')
detail_sub1('row-31', '2건 / 588세대', '1건 / 588세대')
detail_sub1('row-31',
            '<div class="warn">119㎡(36평)형은 최근 실거래 2026.01(18억 4,500)로 호가(22억 5,000~23억)보다 20% 안팎 낮습니다. 최저 호가 22억 5,000은 집주인 등록 건이고, 중개사 확인매물 최저는 23억(106동 9/15층)입니다.</div>',
            '<div class="warn">119㎡(36평)형은 최근 실거래 2026.01(18억 4,500)로 호가(23억)보다 20% 안팎 낮습니다. 22억 5,000 집주인 등록 매물이 목록에서 사라져 최저 호가는 23억(106동 9/15층, 청구공인중개사 사무소)입니다.</div>')

# ---------- row-37 이매진흥 31평: 14→13건 ----------
set_row('row-37', '<td class="price avg">20억 1,786</td>', '<td class="price avg">20억 1,923</td>')
set_row('row-37', '<td class="hh n">14건</td>', '<td class="hh n">13건</td>')
detail_sub1('row-37', '14건 / 828세대', '13건 / 828세대')

# ---------- row-110 상록수 30평: 13→11건 ----------
set_row('row-110', '<td class="price avg">29억 3,385</td>', '<td class="price avg">29억 1,727</td>')
set_row('row-110', '<td class="hh n">13건</td>', '<td class="hh n">11건</td>')
detail_sub1('row-110', '13건 / 740세대', '11건 / 740세대')

# ---------- row-115 푸른마을 25평: 26→25건 ----------
set_row('row-115', '<td class="price avg">23억 2,115</td>', '<td class="price avg">23억 2,200</td>')
set_row('row-115', '<td class="hh n">26건</td>', '<td class="hh n">25건</td>')
detail_sub1('row-115', '26건 / 930세대', '25건 / 930세대')

# ---------- TOP3 갱신 ----------
set_top('row-24', ['2668026438', '2668317292', '2669860949'])
set_top('row-31', ['2665192720'])

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
