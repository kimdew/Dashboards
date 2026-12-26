# -*- coding: utf-8 -*-
# 2026-12-26 12:00 점검 반영:
#  - 이매삼성 27평 최저가 하락 17억 → 16억 8,000 (같은 매물 2670002725 호가 하락, avg 17억 7,714→17억 7,429, gap +3.0%→+1.8%)
#  - 삼익 26평 최저매물 빠짐 21억 9,000 → 22억 (2667292922 소멸, avg 23억 8,857→23억 9,593, n 28→27, gap -4.8%→-4.3%)
#  - 이매청구 32평 n 9→10 (+신규 2670231237 203,000), avg 20억 9,556→20억 8,900, TOP3 3위 교체
#  - 올림픽훼밀리타운 31평 avg 24억 6,629→24억 6,343 (104A 223/228/230 새 매물번호로 교체, 103B 2건 소멸·2건 신규), TOP3 교체
#  - 장미1단지코오롱 32평 TOP3 2위 교체(2670243538), 장미8단지현대 27평 TOP3 3위 교체(2670246769)
#  - 총 실매물 674건 유지, 전체 매물평균 21억 2,016→21억 2,007
import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-13/data/raw.jsonl'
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
sub1('Last updated: 2026-12-26 09:00 KST', 'Last updated: 2026-12-26 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-25 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-26 09:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>')
sub1('<div class="v" id="k-avg">21억 2,016</div>', '<div class="v" id="k-avg">21억 2,007</div>')

# ---------- chg-list (실제 최저가 변동만 추가) ----------
chg_items = [
    ('<li class="chg-item"><a class="nm" href="#row-2">이매삼성 27평</a><span class="chg-tag down">최저가 하락</span>'
     '<span class="chg-val">17억 → <b>16억 8,000</b> · 1003동 1/14층 남향 91㎡ '
     '(합동공인중개사사무소, 중개사 3곳, 확인 26.12.24; 「추천급매,특별정비구역,샷시포함올수리,남향로얄,앞정원,이」 — '
     '기존 최저 매물 2670002725의 호가가 17억 → 16억 8,000으로 내려 최저가 하락. 16억 8,000 동일가 1건, '
     '직전 공동 최저 2670064586(170,000, 삼성공인중개사사무소)은 2위로 밀림. 매물 7건 유지, 평균 17억 7,714 → 17억 7,429, '
     '실거래 16억 5,000 대비 +3.0% → +1.8%)</span>'
     '<span class="chg-diff down">-2,000만</span><span class="chg-time">12-26 12:00 점검</span></li>\n'),
    ('<li class="chg-item"><a class="nm" href="#row-101">삼익 26평</a><span class="chg-tag up">최저매물 빠짐</span>'
     '<span class="chg-val">21억 9,000 → <b>22억</b> · 403동 저/15층 남향 86㎡ '
     '(제일공인중개사사무소, 확인 26.12.11; 직전 최저 405동 저/15층 남향 미래원공인중개사사무소 21억 9,000(2667292922) 매물이 '
     '목록에서 사라져 최저가 22억으로 상승. 22억 동일가 3건 — 403동 제일공인중개사사무소(2667334544) · '
     '405동 남서울부동산중개법인주식회사(2668521489) · 405동 제일공인중개사사무소(2670020463, 확인 26.12.24). '
     '매물 28→27건, 평균 23억 8,857 → 23억 9,593)</span>'
     '<span class="chg-diff up">+1,000만</span><span class="chg-time">12-26 12:00 점검</span></li>\n'),
]
sub1('      <ul class="chg-list">\n', '      <ul class="chg-list">\n' + ''.join(chg_items))

# ---------- 최저가·평균·건수 변동 행 ----------
# row-2 이매삼성 27평
set_row('row-2', '<td class="price min">17억 <span class="flr">1/14층</span></td>',
        '<td class="price min">16억 8,000 <span class="flr">1/14층</span></td>')
set_row('row-2', '<td class="price avg">17억 7,714</td>', '<td class="price avg">17억 7,429</td>')
set_row('row-2', '<td class="gap up">+3.0%</td>', '<td class="gap up">+1.8%</td>')
detail_sub1('row-2', '<span class="k">최저 호가 − 실거래</span><span class="v">5,000 (+3.0%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">3,000 (+1.8%)</span>')

# row-33 이매청구 32평
set_row('row-33', '<td class="price avg">20억 9,556</td>', '<td class="price avg">20억 8,900</td>')
set_row('row-33', '<td class="hh n">9건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-33', '9건 / 710세대', '10건 / 710세대')

# row-101 삼익 26평
set_row('row-101', '<td class="price min">21억 9,000 <span class="flr">저/15층</span></td>',
        '<td class="price min">22억 <span class="flr">저/15층</span></td>')
set_row('row-101', '<td class="price avg">23억 8,857</td>', '<td class="price avg">23억 9,593</td>')
set_row('row-101', '<td class="gap down">-4.8%</td>', '<td class="gap down">-4.3%</td>')
set_row('row-101', '<td class="hh n">28건</td>', '<td class="hh n">27건</td>')
detail_sub1('row-101', '<span class="k">최저 호가 − 실거래</span><span class="v">-4.8%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-4.3%</span>')
detail_sub1('row-101', '28건 / 645세대', '27건 / 645세대')

# row-117 올림픽훼밀리타운 31평
set_row('row-117', '<td class="price avg">24억 6,629</td>', '<td class="price avg">24억 6,343</td>')

# ---------- TOP3 갱신 ----------
TOP = {
    'row-2': ['2670002725', '2670064586', '2669823935'],
    'row-11': ['2670226978', '2670243538', '2670227067'],
    'row-23': ['2669276598', '2669578771', '2670246769'],
    'row-33': ['2668465985', '2670098034', '2670231237'],
    'row-101': ['2667334544', '2668521489', '2670020463'],
    'row-117': ['2670329097', '2670360201', '2670354592'],
}
for rid, arts in TOP.items():
    set_top(rid, arts)

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len, 'top3 rows', len(TOP))
