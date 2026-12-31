# -*- coding: utf-8 -*-
# 2026-12-31 15:00 점검 반영:
#  - 최저가 하락 1건(신규 최저가): 상록수 30평 27억 5,000 → 27억 4,000 (-1,000만)
#    신규 매물 2671346853 · 108동 고/5층 남향 101㎡ · 리치골드공인중개사사무소 (확인 26.12.31)
#  - 매물 수 689→693건(+4): 이매한신 25평 19→20 · 까치롯데,선경 27평 23→24
#    · 아름5단지풍림 37평 5→6 · 샘터마을 36평 14→15
#  - 55개 행 단순평균 21억 1,429→21억 1,422(-7만)
#  - 평균·건수 변동 6행: row-17 · row-20 · row-26 · row-42 · row-110 · row-113
#  - 최저 층 배지: row-110 상록수 30평 중/5층→고/5층 · gap -1.8%→-2.1%
#  - TOP3 목록 갱신 7행: row-20 · row-37 · row-102 · row-106 · row-110 · row-116 · row-117(104A)
#    (row-23 장미8단지현대 27평은 기존 90㎡ TOP3 유지 규칙대로 미변경)
#  - TOP3 앵커 중개사 수 변동 1행: row-11 #2 2671108367 · 중개사4곳→3곳
#  - 실거래는 하루 1회 09:00 규칙에 따라 09:00 값 유지
import json
import re

RAW = '/workspace/handoffs/🏢-15시-아파트-35개-단지-최저-매물-점검-19/data/raw.jsonl'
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
sub1('Last updated: 2026-12-31 12:00 KST', 'Last updated: 2026-12-31 15:00 KST')
sub1('<span class="chg-badge">직전 점검(12-31 09:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-31 12:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,429</div>', '<div class="v" id="k-avg">21억 1,422</div>')
sub1('<b id="c-total">689</b>', '<b id="c-total">693</b>')
sub1('58<small>개 평형 · 689건</small>', '58<small>개 평형 · 693건</small>')

# ---------- #chg-box: 새 변동 항목 맨 위 추가, 기본 3건 유지(가장 오래된 1건 접힘 맨 위로) ----------
CHG_ITEM = ('<li class="chg-item"><a class="nm" href="#row-110">상록수 30평</a>'
            '<span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">27억 5,000 → <b>27억 4,000</b> · 108동 고/5층 남향 101㎡ (리치골드공인중개사사무소, 확인 26.12.31)</span>'
            '<span class="chg-diff down">-1,000만</span>'
            '<span class="chg-time">12-31 15:00 점검</span></li>')

i0 = h.index('\n      <ul class="chg-list">\n') + len('\n      <ul class="chg-list">\n')
i1 = h.index('\n      </ul>\n      <details class="chg-more">', i0)
lines = [l for l in h[i0:i1].split('\n') if l.strip()]
assert len(lines) == 3, len(lines)
moved = lines.pop()
new_default = CHG_ITEM + '\n' + '\n'.join(lines)
h = h[:i0] + new_default + h[i1:]
j0 = h.index('        <ul class="chg-list">\n') + len('        <ul class="chg-list">\n')
h = h[:j0] + moved + '\n' + h[j0:]
sub1('이전 변동 기록 더보기 (74건)', '이전 변동 기록 더보기 (75건)')

# ---------- 평균·건수 변동 6행 ----------
AC = [
    ('row-17', '17억 9,579', '17억 9,750', 19, 20, '1,184'),
    ('row-20', '18억 1,136', '18억 1,045', None, None, None),
    ('row-26', '18억 522', '18억 458', 23, 24, '1,124'),
    ('row-42', '23억 4,000', '23억 3,333', 5, 6, '876'),
    ('row-110', '29억 2,933', '29억 2,600', None, None, None),
    ('row-113', '27억 6,714', '27억 7,267', 14, 15, '628'),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        if sed:
            detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                        '">%d건 / %s세대</span>' % (nn, sed))

# ---------- row-110 상록수 30평 최저가 하락 + 층 배지 + gap ----------
set_row('row-110', '<td class="price min">27억 5,000 <span class="flr">중/5층</span></td>',
        '<td class="price min">27억 4,000 <span class="flr">고/5층</span></td>')
set_row('row-110', '<td class="gap down">-1.8%</td>', '<td class="gap down">-2.1%</td>')
detail_sub1('row-110', '<span class="k">최저 호가 − 실거래</span><span class="v">-1.8%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-2.1%</span>')

# ---------- TOP3 갱신 7행 ----------
TOPS = [
    ('row-20', ['2665927414', '2670134592', '2668851384'], ''),
    ('row-37', ['2670818819', '2670879751', '2671376270'], ''),
    ('row-102', ['2669004402', '2671079808', '2671382564'], ''),
    ('row-106', ['2670816416', '2670831461', '2671367042'], ''),
    ('row-110', ['2671346853', '2671001314', '2671300350'], ''),
    ('row-116', ['2669561007', '2670684673', '2671063575'], ''),
    ('row-117', ['2671043228', '2671325303', '2671378962'], ' (104A)'),
]
for rid, arts, sfx in TOPS:
    set_top(rid, arts, sfx)

# ---------- TOP3 앵커 중개사 수(회전수) 변동 1행 ----------
RC = [
    ('row-11', '2671108367', '<span>중개사4곳</span>', '<span>중개사3곳</span>'),
]
for rid, art, old, new in RC:
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index(art)
    e = seg.index('</a>', k)
    sub = seg[k:e]
    assert sub.count(old) == 1, (rid, art, old, sub.count(old))
    seg = seg[:k] + sub.replace(old, new, 1) + seg[e:]
    h = h[:i] + seg + h[j:]

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
