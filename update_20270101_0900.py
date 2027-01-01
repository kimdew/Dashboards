# -*- coding: utf-8 -*-
# 2027-01-01 09:00 점검 반영:
#  - 최저가 하락 1건: row-33 이매청구 32평 20억 3,000 → 19억 5,000 (-8,000만, 신규 최저 매물 2670880212
#    608동 5/14층 남향 106㎡ 청구공인중개사 사무소 6곳 확인 26.12.29)
#  - 매물 수 693→683건(-10): 아름4단지두산삼호 30평 22→21 · 이매금강 36평 3→2 · 아름5단지풍림 29평 15→14
#    · 이매동부코오롱 37평 6→4 · 아름7단지효성 36평 8→7 · 한솔마을 25평 10→9 · 한솔마을 33평 26→25
#    · 상록수 27평 24→23 · 가람 30평 14→13
#  - 55개 행 단순평균 21억 1,422→21억 1,355(-67만)
#  - TOP3 목록 갱신 3행: row-31 이매금강 36평(2건) · row-33 이매청구 32평 · row-51 이매동부코오롱 37평
#    (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 변경하지 않음)
#  - TOP3 앵커 중개사 수 변동 3건: row-26 #1 2669123179 10→9곳 · row-13 #2 2669070574 2→1곳 · row-105 #2 2670821006 2→1곳
#  - 실거래 58개 평형 전수 재확인(하루 1회 09:00): 최신 대표값 변동 0건. 최근 3건 목록 변동 1행:
#    row-5 이매삼환 31평 2번째 2026.11.09 4층 13억 → 14억 1,000 (이상거래 배지 유지, gap·최신 실거래 불변)
import json
import re

RAW = '/workspace/handoffs/🏢-09시-아파트-35개-단지-최저-매물-실거래가-점검-8/data/raw.jsonl'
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
sub1('Last updated: 2026-12-31 18:00 KST', 'Last updated: 2027-01-01 09:00 KST')
sub1('<span class="chg-badge">직전 점검(12-31 15:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-31 18:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,422</div>', '<div class="v" id="k-avg">21억 1,355</div>')
sub1('<b id="c-total">693</b>', '<b id="c-total">683</b>')
sub1('58<small>개 평형 · 693건</small>', '58<small>개 평형 · 683건</small>')

# ---------- #chg-box: 새 하락 항목 추가 + 가장 오래된 항목 접힘으로 이동 ----------
NEW_ITEM = ('<li class="chg-item"><a class="nm" href="#row-33">이매청구 32평</a>'
            '<span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">20억 3,000 → <b>19억 5,000</b> · 608동 5/14층 남향 106㎡ (청구공인중개사 사무소, 확인 26.12.29)</span>'
            '<span class="chg-diff down">-8,000만</span><span class="chg-time">01-01 09:00 점검</span></li>')

main_start = h.index('<ul class="chg-list">')
main_end = h.index('</ul>', main_start)
main_seg = h[main_start:main_end]
items = re.findall(r'<li class="chg-item">.*?</li>', main_seg)
assert len(items) == 3, len(items)
moved = items[-1]
assert '상록수 30평' in moved and '12-29 18:00 점검' in moved
new_main_items = [NEW_ITEM] + items[:2]
new_main_seg = '<ul class="chg-list">\n' + '\n'.join(new_main_items) + '\n      '
h = h[:main_start] + new_main_seg + h[main_end:]

more_idx = h.index('<details class="chg-more">')
more_ul = h.index('<ul class="chg-list">', more_idx)
more_ul_end = h.index('</ul>', more_ul)
more_seg = h[more_ul:more_ul_end]
assert more_seg.count('<li class="chg-item">') == 75, more_seg.count('<li class="chg-item">')
assert more_seg.startswith('<ul class="chg-list">\n')
new_more_seg = '<ul class="chg-list">\n' + moved + '\n' + more_seg[len('<ul class="chg-list">\n'):]
h = h[:more_ul] + new_more_seg + h[more_ul_end:]
sub1('<summary>이전 변동 기록 더보기 (75건)</summary>', '<summary>이전 변동 기록 더보기 (76건)</summary>')

# ---------- 평균·건수 변동 9행 ----------
AC = [
    ('row-20', '18억 1,045', '18억 1,095', 22, 21, '1,132'),
    ('row-31', '22억 8,333', '22억 7,500', 3, 2, '588'),
    ('row-33', '20억 9,000', '20억 8,091', None, None, None),
    ('row-41', '20억 133', '20억', 15, 14, '876'),
    ('row-51', None, None, 6, 4, '264'),
    ('row-53', '25억 5,000', '25억 4,286', 8, 7, '388'),
    ('row-107', '25억 1,200', '25억 778', 10, 9, '570'),
    ('row-108', '27억 6,500', '27억 6,360', 26, 25, '570'),
    ('row-109', '25억 9,583', '25억 9,435', 24, 23, '740'),
    ('row-112', '29억 9,429', '29억 9,000', 14, 13, '496'),
]
for rid, ao, an, no, nn, sed in AC:
    if ao is not None:
        set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        if sed:
            detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                        '">%d건 / %s세대</span>' % (nn, sed))

# ---------- row-33 이매청구 32평: 최저가 하락 + 층 배지 + gap ----------
set_row('row-33',
        '<td class="price min">20억 3,000 <span class="flr warn-flr">10/14층</span></td>',
        '<td class="price min">19억 5,000 <span class="flr">5/14층</span></td>')
set_row('row-33', '<td class="gap up">+2.0%</td>', '<td class="gap down">-2.0%</td>')

# ---------- TOP3 갱신 3행 ----------
set_top('row-31', ['2671080473', '2670932111'])
set_top('row-33', ['2670880212', '2668465985', '2670231237'])
set_top('row-51', ['2668371476', '2671088021', '2668649344'])

# ---------- TOP3 앵커 중개사 수(회전수) 변동 3건 ----------
RC = [
    ('row-26', '2669123179', '<span>중개사10곳</span>', '<span>중개사9곳</span>'),
    ('row-13', '2669070574', '<span>중개사2곳</span>', ''),
    ('row-105', '2670821006', '<span>중개사2곳</span>', ''),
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

# ---------- 실거래: row-5 이매삼환 31평 최근 3건 2번째 13억 → 14억 1,000 ----------
set_row('row-5',
        '<div class="dline"><b>13억</b> <span class="out">이상거래</span> <span class="dmeta">26.11.09·4층</span></div>',
        '<div class="dline"><b>14억 1,000</b> <span class="out">이상거래</span> <span class="dmeta">26.11.09·4층</span></div>')
detail_sub1('row-5',
            '<span class="v">2026.11.09 · 13억 <span class="out">이상거래</span> · 4층</span>',
            '<span class="v">2026.11.09 · 14억 1,000 <span class="out">이상거래</span> · 4층</span>')
detail_sub1('row-5',
            '<div class="warn">2026.11.11 3층 <b>18억 1,000</b> 실거래가 반영돼 있습니다. 11.09 4층 13억 거래는 12.08 내역에서 빠졌다가 2026.12.25 재확인에서 다시 표시돼(이상거래) 포함했습니다.</div>',
            '<div class="warn">2026.11.11 3층 <b>18억 1,000</b> 실거래가 반영돼 있습니다. 11.09 4층 14억 1,000 거래는 12.08 내역에서 빠졌다가 2026.12.25 재확인에서 다시 표시돼(이상거래) 포함했습니다(2027.1.1 재확인에서 금액 14억 1,000으로 정정).</div>')

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)

# 보정: row-24 장미8단지현대 30평 gap 표기 누락 정정 (최저 15억 7,000 vs 실거래 15억 8,000 → -0.6%, 종전 0.0% 그대로였음)
# set_row('row-24', '<td class="gap">0.0%</td>', '<td class="gap down">-0.6%</td>')
