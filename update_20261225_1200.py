# -*- coding: utf-8 -*-
# 2026-12-25 12:00 점검 반영: 최저가·평균·건수·실거래 변동 없음.
# 변경: Last updated 시각, chg-box 배지(직전 09:00 대비 변동 없음), 신정1단지주공 25평 TOP3 대표 교체(동일가 12억 5,000).
import re

p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def detail_span(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    i = m.end()
    j = h.index('</details>', i)
    return i, j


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


def anchor(c, t, rank):
    price, fl, dr, bn, no, rn, rc, cf, ft = t
    rk = '' if rank == 1 else ' g'
    loc = '%s · %s층 · %s' % (bn, fl, dr)
    return ANCHOR_TPL.format(c=c, art=no, rk=rk, rank=rank, price=pk(price), loc=loc,
                             feat=feats(ft), meta=metas(rn, rc, cf))


def set_top(rid, c, toplist):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    k = seg.index('최저가 매물 TOP ')
    after = seg[k:]
    a0 = after.index('<a class="deal deal-link"')
    last = None
    for mm in re.finditer(r'<a class="deal deal-link".*?</a>', after, re.S):
        last = mm
    assert last, rid
    anchors = [anchor(c, t, r) for r, t in enumerate(toplist, 1)]
    new_block = '\n                '.join(anchors)
    new_seg = seg[:k] + after[:a0] + new_block + after[last.end():]
    h = h[:i] + new_seg + h[j:]


# ---------- global header / KPI (값 변동 없음) ----------
sub1('Last updated: 2026-12-25 09:00 KST', 'Last updated: 2026-12-25 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-24 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-25 09:00) 대비 변동 없음</span>')

# ---------- TOP3 갱신: 신정1단지주공 25평 (동일가 12억 5,000, 대표 매물 교체) ----------
set_top('row-13', '3745', [
    [125000, '1/18', '남동향', '102동', '2668487230', '보금자리공인중개사사무소', 6, '20261216',
     '입주협의 신분당선 수지학군 학원가 풍부한 생활 인프라 '],
    [125000, '저/18', '남동향', '108동', '2669070574', '연세공인중개사사무소', 2, '20261219',
     '세안고,깨끗,신분당수지구청역세,학군학원우수,햇살잘들음'],
    [125000, '저/18', '남서향', '105동', '2670281991', '열린 공인중개사사무소', 1, '20261225',
     '정상입주,확장,화이트올수리,매우깨끗,지하주차장엘베연결'],
])

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
