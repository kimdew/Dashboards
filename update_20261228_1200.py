# -*- coding: utf-8 -*-
# 2026-12-28 12:00 점검 반영:
#  - 최저가 하락 1건: 이매동신3단지 37평 21억 → 20억 5,000 (기존 최저 매물 2670169870 호가 하락, -5,000만)
#  - 매물 수 657→656건(-1): 이매한신 25평 18→17 · 아름4단지두산삼호 30평 21→20 · 장미1단지동부 32평 6→5 ·
#    장미1단지코오롱 32평 6→7 · 강남데시앙포레 34평 3→4
#  - 55개 행 단순평균 21억 2,061→21억 1,987(-74만)
#  - avg 갱신 9행: row-2·8·17·20·23·45·105·109 (+ min/gap row-45)
#  - TOP3 갱신 15행: row-2·5·8·17·18·35·38·45·47·58·104·105·115·116·117(104A)
#  - 실거래 58개 평형은 09:00 값 유지(재확인 안 함)
import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-15/data/raw.jsonl'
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
sub1('Last updated: 2026-12-28 09:00 KST', 'Last updated: 2026-12-28 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-27 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-28 09:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 2,061</div>', '<div class="v" id="k-avg">21억 1,987</div>')
sub1('<span class="chip">실매물 <b id="c-total">657</b>건</span>',
     '<span class="chip">실매물 <b id="c-total">656</b>건</span>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 657건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 656건</small></div>')

# ---------- chg-list: 이매동신3단지 37평 최저가 하락 ----------
chg_item = ('<li class="chg-item"><a class="nm" href="#row-45">이매동신3단지 37평</a><span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">21억 → <b>20억 5,000</b> · 302동 5/12층 남향 124㎡ '
            '(바른공인중개사사무소, 확인 26.12.24; 「정상입주 가능하고, 반전세끼고 매수도 가능」 — '
            '기존 최저 매물 2670169870의 호가가 21억 → 20억 5,000으로 내려 최저가 하락. 20억 5,000 동일가 1건, '
            '2위 302동 5/12층 동향 청구공인중개사 사무소 22억(2669908785) 유지. 매물 2건 유지, '
            '평균 21억 5,000 → 21억 2,500, 실거래 20억 5,000 대비 +2.4% → 0.0%)</span>'
            '<span class="chg-diff down">-5,000만</span><span class="chg-time">12-28 12:00 점검</span></li>\n')
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + chg_item)

# ---------- 최저가·평균·건수 변동 행 ----------
# row-2 이매삼성 27평: avg 17억 7,429→17억 7,143
set_row('row-2', '<td class="price avg">17억 7,429</td>', '<td class="price avg">17억 7,143</td>')

# row-8 장미1단지동부 32평: avg 16억 1,667→16억 2,400, 6→5건
set_row('row-8', '<td class="price avg">16억 1,667</td>', '<td class="price avg">16억 2,400</td>')
set_row('row-8', '<td class="hh n">6건</td>', '<td class="hh n">5건</td>')
detail_sub1('row-8', '6건 / 1,134세대', '5건 / 1,134세대')

# row-11 장미1단지코오롱 32평: 6→7건 (avg 유지)
set_row('row-11', '<td class="hh n">6건</td>', '<td class="hh n">7건</td>')
detail_sub1('row-11', '6건 / 1,082세대', '7건 / 1,082세대')

# row-17 이매한신 25평: avg 17억 9,833→17억 9,529, 18→17건
set_row('row-17', '<td class="price avg">17억 9,833</td>', '<td class="price avg">17억 9,529</td>')
set_row('row-17', '<td class="hh n">18건</td>', '<td class="hh n">17건</td>')
detail_sub1('row-17', '18건 / 1,184세대', '17건 / 1,184세대')

# row-20 아름4단지두산삼호 30평: avg 18억 1,429→18억 1,500, 21→20건
set_row('row-20', '<td class="price avg">18억 1,429</td>', '<td class="price avg">18억 1,500</td>')
set_row('row-20', '<td class="hh n">21건</td>', '<td class="hh n">20건</td>')
detail_sub1('row-20', '21건 / 1,132세대', '20건 / 1,132세대')

# row-23 장미8단지현대 27평: avg 14억 9,000→14억 8,916
set_row('row-23', '<td class="price avg">14억 9,000</td>', '<td class="price avg">14억 8,916</td>')

# row-45 이매동신3단지 37평: 최저 21억→20억 5,000, avg 21억 5,000→21억 2,500, gap +2.4%→0.0%
set_row('row-45', '<td class="price min">21억 <span class="flr">5/12층</span></td>',
        '<td class="price min">20억 5,000 <span class="flr">5/12층</span></td>')
set_row('row-45', '<td class="price avg">21억 5,000</td>', '<td class="price avg">21억 2,500</td>')
set_row('row-45', '<td class="gap up">+2.4%</td>', '<td class="gap">0.0%</td>')

# row-105 강남데시앙포레 34평: avg 24억 6,667→24억 5,000, 3→4건
set_row('row-105', '<td class="price avg">24억 6,667</td>', '<td class="price avg">24억 5,000</td>')
set_row('row-105', '<td class="hh n">3건</td>', '<td class="hh n">4건</td>')
detail_sub1('row-105', '3건 / 787세대', '4건 / 787세대')

# row-109 상록수 27평: avg 26억 654→26억 577
set_row('row-109', '<td class="price avg">26억 654</td>', '<td class="price avg">26억 577</td>')

# ---------- TOP3 갱신 15행 ----------
TOP = {
    'row-2': ['2670064586', '2670577562', '2670405903'],
    'row-5': ['2670541067', '2669317128', '2669035068'],
    'row-8': ['2670027075', '2667032674', '2668984123'],
    'row-17': ['2670176333', '2670517714', '2667849418'],
    'row-18': ['2667907795', '2668146020', '2669070268'],
    'row-35': ['2669551991', '2669611601', '2670520633'],
    'row-38': ['2666782653', '2670515650', '2667722060'],
    'row-45': ['2670169870', '2669908785'],
    'row-47': ['2669803638', '2670196713', '2669685538'],
    'row-58': ['2669755529', '2670518212', '2666646638'],
    'row-104': ['2670593262', '2667296271', '2668941555'],
    'row-105': ['2665249269', '2670597155', '2669566720'],
    'row-115': ['2668953109', '2668156304', '2670210218'],
    'row-116': ['2669561007', '2670573056', '2670585451'],
    'row-117': ['2670557318', '2670574377', '2670531591'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len, 'top3 rows', len(TOP))
