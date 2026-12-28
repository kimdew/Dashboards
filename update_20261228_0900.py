# -*- coding: utf-8 -*-
# 2026-12-28 09:00 점검 반영:
#  - 최저가 변동 0건(하락 0 · 신규 최저가 0 · 최저매물 빠짐 0) — 55개 행 최저가·gap 모두 직전(12-27 18:00)과 동일
#  - 매물 수 669→657건(-12): 이매삼성 32평 10→9 · 아름4단지두산삼호 30평 22→21 · 이매청구 32평 10→9 ·
#    아름5단지풍림 29평 15→14 · 이매성지 31평 24→21 · 한솔마을 25평 12→10 · 상록수 27평 27→26 ·
#    샘터마을 36평 12→10 (증가 없음). 55개 행 단순평균 21억 2,008→21억 2,061(+53만)
#  - TOP3 교체 4행: row-3(이매삼성 32평) · row-49(이매성지 31평) · row-109(상록수 27평) · row-113(샘터마을 36평)
#  - 최저 대표매물 교체에 따른 층 배지: row-3 15/15층(탑층)→9/15층 · row-49 1/12층→4/12층 (최저가 동일)
#  - 평균 갱신 9행: row-3·20·33·41·49·107·109·113·115 (row-115는 건수 유지·평균만)
#  - 실거래 58개 평형 전수 재확인: 대표값·최근 3건 변동 0건 (12-27 09:00 값 유지)
import json
import re

RAW = '/workspace/handoffs/🏢-09시-아파트-35개-단지-최저-매물-실거래가-점검-4/data/raw.jsonl'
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
sub1('Last updated: 2026-12-27 18:00 KST', 'Last updated: 2026-12-28 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-27 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-27 18:00) 대비 변동 없음</span>')
sub1('<div class="v" id="k-avg">21억 2,008</div>', '<div class="v" id="k-avg">21억 2,061</div>')
sub1('<span class="chip">실매물 <b id="c-total">669</b>건</span>',
     '<span class="chip">실매물 <b id="c-total">657</b>건</span>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 669건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 657건</small></div>')

# ---------- row-3 이매삼성 32평: 10→9건, avg 20억 4,000→20억 5,000, 최저 대표 9/15층, TOP3 ----------
set_row('row-3', '<td class="price min">19억 5,000 <span class="flr warn-flr">15/15층(탑층)</span></td>',
        '<td class="price min">19억 5,000 <span class="flr">9/15층</span></td>')
set_row('row-3', '<td class="price avg">20억 4,000</td>', '<td class="price avg">20억 5,000</td>')
set_row('row-3', '<td class="hh n">10건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-3', '10건 / 1,162세대', '9건 / 1,162세대')

# ---------- row-20 아름4단지두산삼호 30평: 22→21건, avg 18억 1,364→18억 1,429 ----------
set_row('row-20', '<td class="price avg">18억 1,364</td>', '<td class="price avg">18억 1,429</td>')
set_row('row-20', '<td class="hh n">22건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-20', '22건 / 1,132세대', '21건 / 1,132세대')

# ---------- row-33 이매청구 32평: 10→9건, avg 20억 8,900→20억 8,778 ----------
set_row('row-33', '<td class="price avg">20억 8,900</td>', '<td class="price avg">20억 8,778</td>')
set_row('row-33', '<td class="hh n">10건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-33', '10건 / 710세대', '9건 / 710세대')

# ---------- row-41 아름5단지풍림 29평: 15→14건, avg 20억 67→19억 9,929 ----------
set_row('row-41', '<td class="price avg">20억 67</td>', '<td class="price avg">19억 9,929</td>')
set_row('row-41', '<td class="hh n">15건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-41', '15건 / 876세대', '14건 / 876세대')

# ---------- row-49 이매성지 31평: 24→21건, avg 20억 5,458→20억 6,333, 최저 대표 4/12층, TOP3 ----------
set_row('row-49', '<td class="price min">19억 5,000 <span class="flr warn-flr">1/12층</span></td>',
        '<td class="price min">19억 5,000 <span class="flr">4/12층</span></td>')
set_row('row-49', '<td class="price avg">20억 5,458</td>', '<td class="price avg">20억 6,333</td>')
set_row('row-49', '<td class="hh n">24건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-49', '24건 / 168세대', '21건 / 168세대')

# ---------- row-107 한솔마을 25평: 12→10건, avg 25억 1,583→25억 1,400 ----------
set_row('row-107', '<td class="price avg">25억 1,583</td>', '<td class="price avg">25억 1,400</td>')
set_row('row-107', '<td class="hh n">12건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-107', '12건 / 570세대', '10건 / 570세대')

# ---------- row-109 상록수 27평: 27→26건, avg 26억 259→26억 654, TOP3 ----------
set_row('row-109', '<td class="price avg">26억 259</td>', '<td class="price avg">26억 654</td>')
set_row('row-109', '<td class="hh n">27건</td>', '<td class="hh n">26건</td>')
detail_sub1('row-109', '27건 / 740세대', '26건 / 740세대')

# ---------- row-113 샘터마을 36평: 12→10건, avg 27억 4,750→27억 5,700, TOP3 ----------
set_row('row-113', '<td class="price avg">27억 4,750</td>', '<td class="price avg">27억 5,700</td>')
set_row('row-113', '<td class="hh n">12건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-113', '12건 / 628세대', '10건 / 628세대')

# ---------- row-115 푸른마을 25평: 건수 25 유지, avg 23억 2,200→23억 2,320 ----------
set_row('row-115', '<td class="price avg">23억 2,200</td>', '<td class="price avg">23억 2,320</td>')

# ---------- TOP3 갱신 4행 ----------
set_top('row-3', ['2668216945', '2668764226', '2668999981'])
set_top('row-49', ['2665183963', '2665648410', '2668879497'])
set_top('row-109', ['2669894241', '2666586171', '2667848693'])
set_top('row-113', ['2669675974', '2665814408', '2666226850'])

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
