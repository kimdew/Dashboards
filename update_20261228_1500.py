# -*- coding: utf-8 -*-
# 2026-12-28 15:00 점검 반영:
#  - 신규 최저가 진입 1건: 이매금강 36평 23억 → 22억 5,000 (신규 매물 2670674399, 106동 1/15층 남동향, 현대공인중개사사무소, 확인 26.12.28)
#  - 매물 수 656→668건(+12): 아름4단지두산삼호 30평 20→21 · 장미1단지동부 32평 5→6 · 장미8단지현대 27평 24→25 ·
#    이매금강 30평 10→11 · 이매금강 36평 1→2 · 이매청구 32평 9→11 · 이매동신9단지 37평 2→3 ·
#    강남데시앙포레 25평 20→21 · 상록수 30평 11→13 · 푸른마을 31평 9→10
#  - 55개 행 단순평균 21억 1,987→21억 1,963(-24만)
#  - avg 갱신 12행: row-3·8·20·23·30·31·33·48·104·110·112·116
#  - TOP3 갱신 12행: row-2·3·8·26·31·37·38·48·109·112·116·117(104A)
#  - 실거래 58개 평형은 09:00 값 유지(재확인 안 함); gap 재계산은 최저가가 바뀐 row-31만
import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-16/data/raw.jsonl'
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
    return re.sub(r'\s+', ' ', s.replace('()', '')).strip()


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
sub1('Last updated: 2026-12-28 12:00 KST', 'Last updated: 2026-12-28 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-28 09:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-28 12:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,987</div>', '<div class="v" id="k-avg">21억 1,963</div>')
sub1('<span class="chip">실매물 <b id="c-total">656</b>건</span>',
     '<span class="chip">실매물 <b id="c-total">668</b>건</span>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 656건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 668건</small></div>')

# ---------- chg-list: 이매금강 36평 신규 최저가 ----------
chg_item = ('<li class="chg-item"><a class="nm" href="#row-31">이매금강 36평</a><span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">23억 → <b>22억 5,000</b> · 106동 1/15층 남동향 119㎡ '
            '(현대공인중개사사무소, 확인 26.12.28 신규; 「6.7억 세안고 갭투자 가능한 아파트」 — '
            '신규 최저 매물 2670674399 진입. 22억 5,000 동일가 1건, 직전 최저 106동 9/15층 남동향 '
            '청구공인중개사 사무소 23억(2665192720, 확인 26.12.01)은 2위로 밀림. 매물 1→2건, '
            '평균 23억 → 22억 7,500, 실거래 18억 4,500 대비 +24.7% → +22.0%)</span>'
            '<span class="chg-diff down">-5,000만</span><span class="chg-time">12-28 15:00 점검</span></li>\n')
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + chg_item)

# ---------- 최저가·평균·건수 변동 행 ----------
# row-3 이매삼성 32평: avg 20억 5,000→20억 4,222
set_row('row-3', '<td class="price avg">20억 5,000</td>', '<td class="price avg">20억 4,222</td>')

# row-8 장미1단지동부 32평: avg 16억 2,400→16억 1,667, 5→6건
set_row('row-8', '<td class="price avg">16억 2,400</td>', '<td class="price avg">16억 1,667</td>')
set_row('row-8', '<td class="hh n">5건</td>', '<td class="hh n">6건</td>')
detail_sub1('row-8', '5건 / 1,134세대', '6건 / 1,134세대')

# row-20 아름4단지두산삼호 30평: avg 18억 1,500→18억 1,429, 20→21건
set_row('row-20', '<td class="price avg">18억 1,500</td>', '<td class="price avg">18억 1,429</td>')
set_row('row-20', '<td class="hh n">20건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-20', '20건 / 1,132세대', '21건 / 1,132세대')

# row-23 장미8단지현대 27평: avg 14억 8,916→14억 8,960, 24→25건
set_row('row-23', '<td class="price avg">14억 8,916</td>', '<td class="price avg">14억 8,960</td>')
set_row('row-23', '<td class="hh n">24건</td>', '<td class="hh n">25건</td>')
detail_sub1('row-23', '24건 / 2,136세대', '25건 / 2,136세대')

# row-30 이매금강 30평: avg 20억 1,200→20억 2,000, 10→11건
set_row('row-30', '<td class="price avg">20억 1,200</td>', '<td class="price avg">20억 2,000</td>')
set_row('row-30', '<td class="hh n">10건</td>', '<td class="hh n">11건</td>')
detail_sub1('row-30', '10건 / 588세대', '11건 / 588세대')

# row-31 이매금강 36평: 최저 23억→22억 5,000(1/15층), avg 23억→22억 7,500, gap +24.7%→+22.0%, 1→2건
set_row('row-31', '<td class="price min">23억 <span class="flr">9/15층</span></td>',
        '<td class="price min">22억 5,000 <span class="flr warn-flr">1/15층</span></td>')
set_row('row-31', '<td class="price avg">23억</td>', '<td class="price avg">22억 7,500</td>')
set_row('row-31', '<td class="gap up">+24.7%</td>', '<td class="gap up">+22.0%</td>')
set_row('row-31', '<td class="hh n">1건</td>', '<td class="hh n">2건</td>')
detail_sub1('row-31', '1건 / 588세대', '2건 / 588세대')
detail_sub1('row-31',
            '<div class="warn">119㎡(36평)형은 최근 실거래 2026.01(18억 4,500)로 호가(23억)보다 20% 안팎 낮습니다. 22억 5,000 집주인 등록 매물이 목록에서 사라져 최저 호가는 23억(106동 9/15층, 청구공인중개사 사무소)입니다.</div>',
            '<div class="warn">119㎡(36평)형은 최근 실거래 2026.01(18억 4,500)로 호가(22억 5,000~23억)보다 20% 안팎 낮습니다. 최저 호가 22억 5,000은 106동 1/15층 남동향 현대공인중개사사무소 확인매물(신규, 확인 26.12.28)이고, 다음은 23억(106동 9/15층, 청구공인중개사 사무소)입니다.</div>')

# row-33 이매청구 32평: avg 20억 8,778→20억 9,000, 9→11건
set_row('row-33', '<td class="price avg">20억 8,778</td>', '<td class="price avg">20억 9,000</td>')
set_row('row-33', '<td class="hh n">9건</td>', '<td class="hh n">11건</td>')
detail_sub1('row-33', '9건 / 710세대', '11건 / 710세대')

# row-48 이매동신9단지 37평: avg 23억 500→22억 9,667, 2→3건
set_row('row-48', '<td class="price avg">23억 500</td>', '<td class="price avg">22억 9,667</td>')
set_row('row-48', '<td class="hh n">2건</td>', '<td class="hh n">3건</td>')
detail_sub1('row-48', '2건 / 458세대', '3건 / 458세대')

# row-104 강남데시앙포레 25평: avg 22억 5,150→22억 5,857, 20→21건
set_row('row-104', '<td class="price avg">22억 5,150</td>', '<td class="price avg">22억 5,857</td>')
set_row('row-104', '<td class="hh n">20건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-104', '20건 / 787세대', '21건 / 787세대')

# row-110 상록수 30평: avg 29억 1,727→29억 5,692, 11→13건
set_row('row-110', '<td class="price avg">29억 1,727</td>', '<td class="price avg">29억 5,692</td>')
set_row('row-110', '<td class="hh n">11건</td>', '<td class="hh n">13건</td>')
detail_sub1('row-110', '11건 / 740세대', '13건 / 740세대')

# row-112 가람 30평: avg 29억 9,643→29억 9,429
set_row('row-112', '<td class="price avg">29억 9,643</td>', '<td class="price avg">29억 9,429</td>')

# row-116 푸른마을 31평: avg 24억 9,333→24억 7,400, 9→10건
set_row('row-116', '<td class="price avg">24억 9,333</td>', '<td class="price avg">24억 7,400</td>')
set_row('row-116', '<td class="hh n">9건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-116', '9건 / 930세대', '10건 / 930세대')

# ---------- TOP3 갱신 12행 ----------
TOP = {
    'row-2': ['2670577562', '2670655333', '2670405903'],
    'row-3': ['2668216945', '2668764226', '2669831771'],
    'row-8': ['2670027075', '2670618101', '2668984123'],
    'row-26': ['2669123179', '2666825470', '2670120168'],
    'row-31': ['2670674399', '2665192720'],
    'row-37': ['2669915843', '2670161311', '2670629408'],
    'row-38': ['2670515650', '2670624556', '2667722060'],
    'row-48': ['2669990053', '2670626229', '2665390302'],
    'row-109': ['2669894241', '2666586171', '2670075168'],
    'row-112': ['2669502484', '2670671606', '2668354675'],
    'row-116': ['2669561007', '2670585451', '2670654928'],
    'row-117': ['2670678284', '2670677345', '2670666628'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len, 'top3 rows', len(TOP))
