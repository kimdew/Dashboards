# -*- coding: utf-8 -*-
# 2026-12-30 12:00 점검 반영:
#  - 최저가 하락 1건(신규 최저가): 올림픽훼밀리타운 31평 22억 3,000 → 22억 (-3,000만)
#    신규 매물 2671043228 (109동 저/15층 남향 104A㎡, 올림픽LG공인중개사사무소, 중개사 14곳, 확인 26.12.30)
#    동일가 22억 2671048540 (109동 저/15층 남향, 우리공인중개사사무소, 16곳, 확인 26.12.30)
#  - 매물 수 684→687건(+3): 이매한신 25평 18→19 · 이매한신 32평 13→14 · 상록수 30평 14→15 · 샘터마을 36평 12→13 / 이매성지 31평 21→20
#  - 55개 행 단순평균 21억 1,646→21억 1,589(-57만)
#  - 평균·건수 변동 9행: row-17 · row-18 · row-28 · row-44 · row-49 · row-107 · row-110 · row-113 · row-117
#  - TOP3 목록 갱신 14행: row-5 · row-11 · row-28 · row-37 · row-44 · row-47 · row-49 · row-58 · row-103 · row-107 · row-110 · row-113 · row-116 · row-117(104A)
#  - TOP3 앵커 중개사 수 변동 2행: row-2 1위 2670655333 2→3곳 · row-114 3위 2670720630 9→10곳
#  - 최저 층 배지: row-28 1/20층→저/20층 · row-110 4/5층→중/5층 (row-11 16/16층(탑층) 유지)
#  - 실거래: 09:00 값 유지(하루 1회 09:00 확인 원칙), gap row-117 -10.8%→-12.0% (KPI 포함)
#  - row-23 장미8단지현대 27평(90·91㎡ 합산) TOP3는 기존 90㎡ 목록 유지 규칙대로 변경하지 않음(합산 최저 14억 3,000 유지)
import json
import re

RAW = '/workspace/handoffs/🏢-12시-아파트-35개-단지-최저-매물-점검-17/data/raw.jsonl'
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
sub1('Last updated: 2026-12-30 09:00 KST', 'Last updated: 2026-12-30 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-29 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-30 09:00) 대비 최저가 하락 1건</span>')
sub1('<div class="v" id="k-avg">21억 1,646</div>', '<div class="v" id="k-avg">21억 1,589</div>')
sub1('<b id="c-total">684</b>', '<b id="c-total">687</b>')
sub1('58<small>개 평형 · 684건</small>', '58<small>개 평형 · 687건</small>')
sub1('올림픽훼밀리타운 31평 <small style="color:#2563eb">-10.8%</small>',
     '올림픽훼밀리타운 31평 <small style="color:#2563eb">-12.0%</small>')

# ---------- chg-box: 새 항목 맨 위 추가 + 가장 오래된 항목을 접힘 맨 위로 이동 + 건수 73→74 ----------
NEW_ITEM = ('<li class="chg-item"><a class="nm" href="#row-117">올림픽훼밀리타운 31평</a>'
            '<span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">22억 3,000 → <b>22억</b> · 109동 저/15층 남향 104A㎡ '
            '(올림픽LG공인중개사사무소 외, 확인 26.12.30)</span>'
            '<span class="chg-diff down">-3,000만</span>'
            '<span class="chg-time">12-30 12:00 점검</span></li>\n')

cb_start = h.index('<div class="chgbox" id="chg-box">')
ul_open = '<ul class="chg-list">\n'
i0 = h.index(ul_open, cb_start) + len(ul_open)
i1 = h.index('      </ul>\n      <details class="chg-more">', i0)
block = h[i0:i1]
items = [ln for ln in block.split('\n') if ln.strip()]
assert len(items) == 3, len(items)
moved = items[-1]
new_default = NEW_ITEM + '\n'.join(items[:2]) + '\n'
h = h[:i0] + new_default + h[i1:]

det_open = '<ul class="chg-list">\n'
d0 = h.index(det_open, h.index('<details class="chg-more">')) + len(det_open)
h = h[:d0] + moved + '\n' + h[d0:]

sub1('<summary>이전 변동 기록 더보기 (73건)</summary>', '<summary>이전 변동 기록 더보기 (74건)</summary>')

# ---------- 평균·건수 변동 9행 ----------
AC = [
    ('row-17', '17억 9,722', '17억 9,895', 18, 19, '1,184'),
    ('row-18', '20억 1,077', '20억 1,214', 13, 14, '1,184'),
    ('row-28', '12억 2,688', '12억 2,500', None, None, None),
    ('row-44', '20억 3,333', '20억 2,333', None, None, None),
    ('row-49', '20억 6,333', '20억 6,900', 21, 20, '168'),
    ('row-107', '25억 1,300', '25억 1,200', None, None, None),
    ('row-110', '29억 4,214', '29억 2,933', 14, 15, '740'),
    ('row-113', '27억 6,583', '27억 6,077', 12, 13, '628'),
    ('row-117', '24억 6,000', '24억 5,058', None, None, None),
]
for rid, ao, an, no, nn, sed in AC:
    set_row(rid, '<td class="price avg">%s</td>' % ao, '<td class="price avg">%s</td>' % an)
    if no is not None:
        set_row(rid, '<td class="hh n">%d건</td>' % no, '<td class="hh n">%d건</td>' % nn)
        detail_sub1(rid, '">%d건 / %s세대</span>' % (no, sed),
                    '">%d건 / %s세대</span>' % (nn, sed))

# ---------- row-117 올림픽훼밀리타운 31평 최저가 하락 + gap ----------
set_row('row-117', '<td class="price min">22억 3,000 <span class="flr">저/15층</span></td>',
        '<td class="price min">22억 <span class="flr">저/15층</span></td>')
set_row('row-117', '<td class="gap down">-10.8%</td>', '<td class="gap down">-12.0%</td>')
detail_sub1('row-117', '<span class="k">최저 호가 − 실거래</span><span class="v">-10.8%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-12.0%</span>')
detail_sub1('row-117', '104A(18건·최저 22억 3,000)를 합산했습니다.', '104A(18건·최저 22억)를 합산했습니다.')

# ---------- 최저 층 배지 ----------
set_row('row-28', '<td class="price min">11억 2,000 <span class="flr warn-flr">1/20층</span></td>',
        '<td class="price min">11억 2,000 <span class="flr warn-flr">저/20층</span></td>')
set_row('row-110', '<td class="price min">27억 5,000 <span class="flr">4/5층</span></td>',
        '<td class="price min">27억 5,000 <span class="flr">중/5층</span></td>')

# ---------- TOP3 갱신 14행 ----------
TOP = {
    'row-5': ['2670812606', '2671054600', '2669035068'],
    'row-11': ['2671014020', '2670243538', '2670227067'],
    'row-28': ['2667491771', '2671011126', '2666835940'],
    'row-37': ['2670818819', '2670879751', '2671032720'],
    'row-44': ['2666433679', '2670989594', '2669567328'],
    'row-47': ['2669803638', '2670196713', '2670670873'],
    'row-49': ['2665648410', '2668879497', '2666856866'],
    'row-58': ['2669755529', '2671037532', '2666646638'],
    'row-103': ['2670014293', '2670059625', '2671050579'],
    'row-107': ['2670893418', '2670934498', '2670963981'],
    'row-110': ['2671001314', '2671051575', '2669694875'],
    'row-113': ['2671045563', '2665814408', '2666226850'],
    'row-116': ['2669561007', '2670684673', '2670859217'],
    'row-117': ['2671043228', '2671048540', '2671040483'],
}
for rid, arts in TOP.items():
    set_top(rid, arts, ' (104A)' if rid == 'row-117' else '')

# ---------- TOP3 앵커 중개사 수(회전수) 변동 2행 ----------
RC = [
    ('row-2', '2670655333', '<span>중개사2곳</span>', '<span>중개사3곳</span>'),
    ('row-114', '2670720630', '<span>중개사9곳</span>', '<span>중개사10곳</span>'),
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

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
